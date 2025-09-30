"""
Advanced confidence scoring system for action items and decisions
"""
import re
from typing import Dict, List, Optional

def calculate_action_confidence(item: Dict) -> float:
    """Calculate confidence score for action items based on multiple factors"""
    confidence = 0.5  # Base confidence
    
    text = item.get('text', '').lower()
    evidence = item.get('evidence', '').lower()
    
    # Factor 1: Strong commitment words (+0.2)
    strong_commitments = ['will', 'commit', 'promise', 'guarantee', 'responsible', 'accountable']
    if any(word in text for word in strong_commitments):
        confidence += 0.2
        
    # Factor 2: Personal pronouns indicating ownership (+0.15)
    personal_patterns = ['i will', 'i\'ll', 'i am going', 'i need to', 'my responsibility']
    if any(pattern in text for pattern in personal_patterns):
        confidence += 0.15
        
    # Factor 3: Specific deadline mentioned (+0.15)
    deadline_patterns = [
        r'\bby\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b',
        r'\bby\s+\w+\s+\d{1,2}\b',
        r'\bwithin\s+\d+\s+(days?|weeks?)\b',
        r'\bby\s+the\s+end\s+of\b'
    ]
    if any(re.search(pattern, text, re.I) for pattern in deadline_patterns):
        confidence += 0.15
        
    # Factor 4: Person assignment mentioned (+0.1)
    if item.get('owner'):
        confidence += 0.1
        
    # Factor 5: Evidence quality (+0.1 if different from text)
    if evidence and evidence != text and len(evidence) > 20:
        confidence += 0.1
        
    # Factor 6: Timestamp presence (+0.05)
    if item.get('ts'):
        confidence += 0.05
        
    # Factor 7: Priority indicators (+0.05-0.1)
    priority_words = ['urgent', 'critical', 'important', 'asap', 'immediately']
    if any(word in text for word in priority_words):
        confidence += 0.1
    elif item.get('priority') == 'High':
        confidence += 0.05
        
    # Cap at 1.0
    return min(confidence, 1.0)

def calculate_decision_confidence(item: Dict) -> float:
    """Calculate confidence score for decisions based on multiple factors"""
    confidence = 0.6  # Base confidence (decisions are generally more concrete)
    
    text = item.get('text', '').lower()
    
    # Factor 1: Strong decision words (+0.2)
    strong_decisions = ['decided', 'agreed', 'approved', 'confirmed', 'finalized', 'resolved']
    if any(word in text for word in strong_decisions):
        confidence += 0.2
        
    # Factor 2: Consensus indicators (+0.15)
    consensus_patterns = ['unanimously', 'everyone agrees', 'team agrees', 'all agree', 'consensus']
    if any(pattern in text for pattern in consensus_patterns):
        confidence += 0.15
        
    # Factor 3: Authority figures mentioned (+0.1)
    authority_patterns = ['board', 'executive', 'management', 'ceo', 'director', 'approved by']
    if any(pattern in text for pattern in authority_patterns):
        confidence += 0.1
        
    # Factor 4: Specific outcome mentioned (+0.05)
    if len(text) > 50:  # Longer decisions tend to be more specific
        confidence += 0.05
        
    # Cap at 1.0
    return min(confidence, 1.0)

def calculate_context_score(items: List[Dict], current_index: int) -> float:
    """Calculate context-based confidence using surrounding sentences"""
    if not items or current_index < 0 or current_index >= len(items):
        return 0.0
        
    context_score = 0.0
    current_text = items[current_index].get('text', '').lower()
    
    # Check previous sentence for setup context
    if current_index > 0:
        prev_text = items[current_index - 1].get('text', '').lower()
        setup_words = ['so', 'therefore', 'next', 'action item', 'todo', 'task']
        if any(word in prev_text for word in setup_words):
            context_score += 0.1
            
    # Check next sentence for confirmation context
    if current_index < len(items) - 1:
        next_text = items[current_index + 1].get('text', '').lower()
        confirm_words = ['confirmed', 'agreed', 'sounds good', 'perfect', 'exactly']
        if any(word in next_text for word in confirm_words):
            context_score += 0.1
            
    return context_score

def enhance_with_confidence(items: List[Dict], item_type: str = 'action') -> List[Dict]:
    """Enhance items with confidence scores"""
    enhanced_items = []
    
    for i, item in enumerate(items):
        enhanced_item = item.copy()
        
        if item_type == 'action':
            base_confidence = calculate_action_confidence(item)
        else:  # decision
            base_confidence = calculate_decision_confidence(item)
            
        context_confidence = calculate_context_score(items, i)
        
        # Combine base and context confidence
        final_confidence = min(base_confidence + context_confidence, 1.0)
        enhanced_item['confidence'] = round(final_confidence, 3)
        
        enhanced_items.append(enhanced_item)
    
    # Sort by confidence (highest first)
    enhanced_items.sort(key=lambda x: x.get('confidence', 0), reverse=True)
    
    return enhanced_items
