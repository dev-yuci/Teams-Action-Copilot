from typing import List, Dict, Tuple

def guardrail_filter(cands: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """Simple guardrail: keep items with evidence and timestamp, flag others"""
    passed, flagged = [], []
    
    for c in cands:
        evidence = c.get('evidence', '').strip()
        timestamp = c.get('ts', '').strip()
        
        # Quality checks
        has_good_evidence = len(evidence) >= 30  # At least 30 characters
        has_timestamp = bool(timestamp)
        has_minimal_evidence = len(evidence) >= 15
        
        # Flag if evidence is too short
        if len(evidence) < 15:
            flagged.append(c)
        # Flag if no timestamp and short evidence
        elif not has_timestamp and len(evidence) < 40:
            flagged.append(c)
        # Flag if looks like header/title
        elif any(word in evidence.lower() for word in ['özet', 'summary', 'başlık', 'title', 'header']):
            flagged.append(c)
        # Otherwise pass
        else:
            passed.append(c)
    
    return passed, flagged
