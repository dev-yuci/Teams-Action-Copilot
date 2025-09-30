#!/usr/bin/env python3
"""
Teams Action Copilot - FastAPI Backend
Modern API server for meeting transcript analysis
"""
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from typing import List, Dict, Optional
import tempfile
import os
from datetime import datetime

# Import our core modules
from core.parser import parse_vtt, parse_docx
from core.heuristics import extract_candidates
from core.guardrail import guardrail_filter
from core.ner import enhance_action_item, enhance_decision_item
from core.export import export_docx, export_csv, get_available_export_options
from core.redact import redact_pii
from core.confidence import enhance_with_confidence
from core.analytics import MeetingAnalytics
from ml.predict import score_sentences

# Initialize FastAPI app
app = FastAPI(
    title="Teams Action Copilot API",
    description="AI-powered meeting transcript analysis with action item extraction",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "service": "Teams Action Copilot API",
        "version": "2.0.0",
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/api/health")
async def health_check():
    """Detailed health check with system status"""
    try:
        # Test ML model
        test_result = score_sentences(["test sentence"])
        ml_status = "healthy" if test_result else "model_not_loaded"
        
        return {
            "status": "healthy",
            "components": {
                "api": "healthy",
                "ml_model": ml_status,
                "parser": "healthy",
                "ner": "healthy"
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

@app.post("/api/analyze")
async def analyze_transcript(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    use_model: bool = Form(True),
    pii_redaction: bool = Form(False)
):
    """
    Analyze meeting transcript and extract action items & decisions
    
    - **file**: Upload .vtt or .docx transcript file
    - **text**: Or paste transcript text directly
    - **use_model**: Use ML model for ranking (default: true)
    - **pii_redaction**: Enable PII masking (default: false)
    """
    
    if not file and not text:
        raise HTTPException(
            status_code=400,
            detail="Either file upload or text input is required"
        )
    
    try:
        # Parse input
        items = []
        
        if file:
            # Handle file upload
            content = await file.read()
            
            if file.filename.lower().endswith('.vtt'):
                items = parse_vtt(content)
            elif file.filename.lower().endswith('.docx'):
                items = parse_docx(content)
            else:
                raise HTTPException(
                    status_code=400,
                    detail="Unsupported file format. Please use .vtt or .docx files."
                )
        
        elif text:
            # Handle text input
            lines = [line.strip() for line in text.splitlines() if line.strip()]
            items = [
                {'ts': '', 'speaker': '', 'text': line, 'line': i}
                for i, line in enumerate(lines)
            ]
        
        if not items:
            raise HTTPException(
                status_code=400,
                detail="No content could be parsed from the input"
            )
        
        # Apply PII redaction if requested
        if pii_redaction:
            for item in items:
                item['text'] = redact_pii(item['text'])
        
        # Extract candidates using heuristics
        actions, decisions = extract_candidates(items)
        
        # Apply ML model if requested and available (only for confidence scoring)
        if use_model and len(items) > 0:
            texts = [item['text'] for item in items]
            scores = score_sentences(texts)
            
            if scores:
                try:
                    predictions = scores['classes']  # List of predictions for each text
                    probabilities = scores['probabilities']  # Probability matrix
                    class_names = scores.get('class_names', ['ACTION', 'DECISION', 'OTHER'])
                    
                    # Find class indices
                    idx_action = class_names.index('ACTION') if 'ACTION' in class_names else None
                    idx_decision = class_names.index('DECISION') if 'DECISION' in class_names else None
                    
                    # Only use ML for confidence scoring, don't add new items
                    if idx_action is not None and probabilities:
                        for action in actions:
                            # Find corresponding item in original items list
                            line_idx = action.get('line', 0)
                            if line_idx < len(probabilities):
                                action['ml_confidence'] = probabilities[line_idx][idx_action]
                    
                    if idx_decision is not None and probabilities:
                        for decision in decisions:
                            # Find corresponding item in original items list
                            line_idx = decision.get('line', 0)
                            if line_idx < len(probabilities):
                                decision['ml_confidence'] = probabilities[line_idx][idx_decision]
                
                except Exception as e:
                    # ML model error, continue without it
                    pass
        
        # Simple duplicate removal by text content
        def remove_duplicates(items):
            seen = set()
            unique = []
            for item in items:
                text = item.get('text', '').strip()
                if text and text not in seen:
                    seen.add(text)
                    unique.append(item)
            return unique
        
        # Remove duplicates
        actions = remove_duplicates(actions)
        decisions = remove_duplicates(decisions)
        
        # Simple timestamp sorting
        def sort_by_timestamp(items):
            def get_sort_key(item):
                ts = item.get('ts', '')
                if ts and ':' in ts:
                    try:
                        # Parse HH:MM format
                        parts = ts.split(':')
                        hours = int(parts[0])
                        minutes = int(parts[1])
                        return hours * 60 + minutes
                    except:
                        return 9999  # Invalid timestamps go to end
                return 9999  # No timestamp goes to end
            
            return sorted(items, key=get_sort_key)
        
        # Sort by timestamp
        actions = sort_by_timestamp(actions)
        decisions = sort_by_timestamp(decisions)
        
        # Enhance with NER
        enhanced_actions = [enhance_action_item(action) for action in actions]
        enhanced_decisions = [enhance_decision_item(decision) for decision in decisions]
        
        # Enhance with confidence scoring
        enhanced_actions = enhance_with_confidence(enhanced_actions, 'action')
        enhanced_decisions = enhance_with_confidence(enhanced_decisions, 'decision')
        
        # Apply guardrail filtering
        passed_actions, flagged_actions = guardrail_filter(enhanced_actions)
        
        # Generate summary statistics
        total_assignees = len(set([a.get('owner', '') for a in passed_actions if a.get('owner')]))
        high_priority_count = len([a for a in passed_actions if a.get('priority') == 'High'])
        
        summary = {
            "total_decisions": len(enhanced_decisions),
            "total_actions": len(passed_actions),
            "flagged_actions": len(flagged_actions),
            "unique_assignees": total_assignees,
            "high_priority_actions": high_priority_count,
            "transcript_lines": len(items)
        }
        
        # Add more detailed analytics
        total_items = max(len(items), 1)
        
        # Calculate success rate based on found items vs total lines
        success_rate = ((len(passed_actions) + len(enhanced_decisions)) / total_items) * 100 if total_items > 0 else 0
        
        # Calculate average confidence scores from actual items
        action_confidence = sum([a.get('confidence', 0.5) for a in passed_actions]) / max(len(passed_actions), 1) if passed_actions else 0
        decision_confidence = sum([d.get('confidence', 0.6) for d in enhanced_decisions]) / max(len(enhanced_decisions), 1) if enhanced_decisions else 0
        
        # Enhanced analytics with more detailed metrics
        priority_distribution = {}
        for action in passed_actions:
            priority = action.get('priority', 'Medium')
            priority_distribution[priority] = priority_distribution.get(priority, 0) + 1
        
        # Calculate confidence distribution
        high_confidence_actions = len([a for a in passed_actions if a.get('confidence', 0) >= 0.8])
        medium_confidence_actions = len([a for a in passed_actions if 0.6 <= a.get('confidence', 0) < 0.8])
        low_confidence_actions = len([a for a in passed_actions if a.get('confidence', 0) < 0.6])
        
        # Owner analysis
        owners_with_multiple_tasks = {}
        for action in passed_actions:
            owner = action.get('owner')
            if owner:
                owners_with_multiple_tasks[owner] = owners_with_multiple_tasks.get(owner, 0) + 1
        
        analytics = {
            "confidence_scores": {
                "actions": round(action_confidence, 2),
                "decisions": round(decision_confidence, 2),
                "distribution": {
                    "high_confidence": high_confidence_actions,
                    "medium_confidence": medium_confidence_actions,
                    "low_confidence": low_confidence_actions
                }
            },
            "language_detection": {
                "turkish_content": round(len([item for item in items if any(tr_word in item['text'].lower() for tr_word in ['ve', 'bir', 'bu', 'için', 'kadar', 'ile', 'yapacağım', 'edeceğim'])]) / total_items * 100, 1),
                "english_content": round(len([item for item in items if any(en_word in item['text'].lower() for en_word in ['and', 'the', 'for', 'with', 'will', 'agreed', 'decided', 'by'])]) / total_items * 100, 1)
            },
            "quality_metrics": {
                "success_rate": round(success_rate, 1),
                "items_with_timestamps": round(len([item for item in items if item.get('ts', '').strip()]) / total_items * 100, 1),
                "items_with_speakers": round(len([item for item in items if item.get('speaker', '').strip()]) / total_items * 100, 1),
                "average_line_length": round(sum([len(item['text']) for item in items]) / total_items, 1),
                "items_per_line": round(((len(passed_actions) + len(enhanced_decisions)) / total_items) * 100, 1)
            },
            "priority_distribution": priority_distribution,
            "workload_analysis": {
                "total_assignees": total_assignees,
                "max_tasks_per_person": max(owners_with_multiple_tasks.values()) if owners_with_multiple_tasks else 0,
                "assignees_with_multiple_tasks": len([owner for owner, count in owners_with_multiple_tasks.items() if count > 1]),
                "unassigned_actions": len([a for a in passed_actions if not a.get('owner')])
            }
        }
        
        # Advanced analytics (new)
        meeting_analytics = MeetingAnalytics()
        advanced_analytics = {
            'meeting_efficiency': meeting_analytics.calculate_meeting_efficiency(items, enhanced_decisions, passed_actions),
            'sentiment_analysis': meeting_analytics.analyze_sentiment(items),
            'team_performance': meeting_analytics.analyze_team_performance(items, enhanced_decisions, passed_actions)
        }
        
        return {
            "success": True,
            "summary": summary,
            "decisions": enhanced_decisions,
            "actions": passed_actions,
            "flagged_actions": flagged_actions,
            "analytics": analytics,
            "advanced_analytics": advanced_analytics,  # New advanced analytics
            "processing_info": {
                "pii_redacted": pii_redaction,
                "ml_model_used": use_model and 'scores' in locals() and scores is not None,
                "timestamp": datetime.now().isoformat(),
                "cache_key": f"{hash(str(items[:5]))}-{len(items)}",  # Unique identifier to prevent caching issues
                "heuristic_matches": len(items),
                "guardrail_pass_rate": round((len(passed_actions) / max(len(passed_actions) + len(flagged_actions), 1)) * 100, 1)
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}"
        )

@app.post("/api/export/options")
async def get_export_options(analysis_data: dict):
    """Get available export filtering options"""
    try:
        options = get_available_export_options(
            actions=analysis_data.get('actions', []),
            decisions=analysis_data.get('decisions', [])
        )
        return {"success": True, "options": options}
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get export options: {str(e)}"
        )

@app.post("/api/export/docx")
async def export_to_docx(request_data: dict):
    """Export analysis results to DOCX format with filtering options"""
    try:
        analysis_data = request_data.get('analysis_data', {})
        export_options = request_data.get('export_options', {})
        
        summary_list = [
            f"{analysis_data['summary']['total_decisions']} decision(s) recorded.",
            f"{analysis_data['summary']['total_actions']} action item(s) with evidence.",
            f"{analysis_data['summary']['unique_assignees']} unique assignee(s) identified.",
            f"{analysis_data['summary']['high_priority_actions']} high priority action(s)."
        ]
        
        docx_bytes = export_docx(
            summary_list,
            analysis_data['decisions'],
            analysis_data['actions'],
            analytics=analysis_data.get('analytics'),
            export_options=export_options
        )
        
        # Generate filename based on filters
        filename_parts = ['meeting_analysis']
        if export_options.get('priorities') and export_options['priorities'] != ['all']:
            filename_parts.append('_'.join(export_options['priorities']).lower())
        if export_options.get('time_range'):
            tr = export_options['time_range']
            if tr.get('start') or tr.get('end'):
                filename_parts.append(f"{tr.get('start', '00-00').replace(':', '-')}_to_{tr.get('end', '23-59').replace(':', '-')}")
        
        filename = '_'.join(filename_parts) + f"_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.docx') as tmp:
            tmp.write(docx_bytes)
            tmp_path = tmp.name
        
        return FileResponse(
            tmp_path,
            media_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            filename=filename
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"DOCX export failed: {str(e)}"
        )

@app.post("/api/export/csv")
async def export_to_csv(request_data: dict):
    """Export action items to CSV format with filtering options"""
    try:
        analysis_data = request_data.get('analysis_data', {})
        export_options = request_data.get('export_options', {})
        
        csv_bytes = export_csv(
            actions=analysis_data.get('actions', []),
            export_options=export_options
        )
        
        # Generate filename based on filters
        filename_parts = ['action_items']
        if export_options.get('priorities') and export_options['priorities'] != ['all']:
            filename_parts.append('_'.join(export_options['priorities']).lower())
        
        filename = '_'.join(filename_parts) + f"_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv', mode='wb') as tmp:
            tmp.write(csv_bytes)
            tmp_path = tmp.name
        
        return FileResponse(
            tmp_path,
            media_type='text/csv',
            filename=filename
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"CSV export failed: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
