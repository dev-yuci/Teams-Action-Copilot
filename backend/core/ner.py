#!/usr/bin/env python3
"""
Named Entity Recognition for person names and dates
"""
import re
from typing import List, Dict, Optional
from datetime import datetime, timedelta

# Enhanced person name patterns with context awareness
PERSON_PATTERNS = re.compile(r"""
    # Turkish names (expanded list)
    \b(Ahmet|Ali|Mehmet|Mustafa|Hasan|İbrahim|Ömer|Emre|Burak|Can|Cem|Deniz|Ege|Furkan|
    Gökhan|Halil|Kemal|Murat|Onur|Ozan|Serkan|Tolga|Umut|Volkan|Yusuf|
    Fatma|Ayşe|Emine|Hatice|Zeynep|Merve|Elif|Seda|Burcu|Cansu|Derya|Ebru|
    Gizem|Hande|Ipek|Jale|Kübra|Leyla|Melis|Nalan|Özge|Pınar|Selin|Tuba|Ülkü|Vildan)\b|
    
    # English names (expanded list)
    \b(John|Mike|David|James|Robert|Sarah|Lisa|Mary|Jennifer|Emily|Jessica|Ashley|Amanda|
    Andrew|Anthony|Brian|Christopher|Daniel|Edward|Frank|George|Henry|Kevin|Mark|Matthew|
    Michael|Nicholas|Paul|Peter|Richard|Steven|Thomas|William|
    Amanda|Angela|Barbara|Betty|Carol|Deborah|Donna|Dorothy|Elizabeth|Helen|Karen|
    Kimberly|Laura|Linda|Margaret|Maria|Nancy|Patricia|Ruth|Sandra|Sharon|Susan)\b|
    
    # Title + Name patterns (more comprehensive)
    \b(Mr|Mrs|Ms|Miss|Dr|Prof|Director|Manager|CEO|CTO|VP|President)\.\s+[A-ZÇĞIİÖŞÜ][a-zçğıiöşü]+\b|
    
    # Name patterns with context (someone will/should/needs to)
    \b([A-ZÇĞIİÖŞÜ][a-zçğıiöşü]+)\s+(will|should|needs?\s+to|is\s+going\s+to|gonna|must)\b|
    \b([A-ZÇĞIİÖŞÜ][a-zçğıiöşü]+)\s+(yapacak|edecek|olacak|gerekiyor)\b|
    
    # Assignment patterns
    \bassign\s+(this\s+)?to\s+([A-ZÇĞIİÖŞÜ][a-zçğıiöşü]+)\b|
    \b([A-ZÇĞIİÖŞÜ][a-zçğıiöşü]+)\s+is\s+responsible\s+for\b|
    \b([A-ZÇĞIİÖŞÜ][a-zçğıiöşü]+)\s+sorumlu\b
""", re.I | re.X)

# Date patterns
DATE_PATTERNS = re.compile(r"""(
    # English dates
    \b(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\b|
    \b(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}\b|
    \b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b|
    \bnext\s+(week|month|quarter)\b|
    \b(tomorrow|today|yesterday)\b|
    \bby\s+(end\s+of\s+)?(week|month|quarter)\b|
    
    # Turkish dates
    \b(pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar)\b|
    \b(ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)\s+\d{1,2}\b|
    \b\d{1,2}[/.]\d{1,2}[/.]\d{2,4}\b|
    \bgelecek\s+(hafta|ay|çeyrek)\b|
    \b(yarın|bugün|dün)\b|
    \b(hafta|ay|çeyrek)\s+(sonu|sonuna)\s+kadar\b|
    \b\w+\s*(ya|ye)\s*kadar\b  # "Cuma'ya kadar" pattern
)""", re.I | re.X)

# Time patterns
TIME_PATTERNS = re.compile(r"""(
    \b\d{1,2}:\d{2}(\s*(AM|PM))?\b|
    \b(morning|afternoon|evening|night)\b|
    \b(sabah|öğlen|akşam|gece)\b|
    \bsaat\s+\d{1,2}(:\d{2})?\b
)""", re.I | re.X)

def extract_persons(text: str) -> List[str]:
    """Extract person names from text"""
    matches = PERSON_PATTERNS.findall(text)
    persons = []
    
    for match in matches:
        if isinstance(match, tuple):
            # Get the first non-empty match from the group
            person = next((m for m in match if m), "")
        else:
            person = match
            
        if person and len(person) > 1 and not person.lower() in ['the', 'to', 'by', 'for', 'at', 'in', 'on', 'with']:
            persons.append(person.strip())
    
    return list(set(persons))  # Remove duplicates

def extract_dates(text: str) -> List[str]:
    """Extract dates from text"""
    matches = DATE_PATTERNS.findall(text)
    dates = []
    
    for match in matches:
        if isinstance(match, tuple):
            # Get the first non-empty match from the group
            date = next((m for m in match if m), "")
        else:
            date = match
            
        if date and len(date) > 1:
            dates.append(date.strip())
    
    return list(set(dates))  # Remove duplicates

def extract_times(text: str) -> List[str]:
    """Extract times from text"""
    matches = TIME_PATTERNS.findall(text)
    times = []
    
    for match in matches:
        if isinstance(match, tuple):
            # Get the first non-empty match from the group
            time = next((m for m in match if m), "")
        else:
            time = match
            
        if time and len(time) > 1:
            times.append(time.strip())
    
    return list(set(times))  # Remove duplicates

def normalize_date(date_str: str) -> Optional[str]:
    """Normalize date string to a standard format"""
    date_str = date_str.lower().strip()
    
    # Day mappings
    day_mapping = {
        'monday': 'Pazartesi', 'tuesday': 'Salı', 'wednesday': 'Çarşamba',
        'thursday': 'Perşembe', 'friday': 'Cuma', 'saturday': 'Cumartesi', 'sunday': 'Pazar',
        'pazartesi': 'Pazartesi', 'salı': 'Salı', 'çarşamba': 'Çarşamba',
        'perşembe': 'Perşembe', 'cuma': 'Cuma', 'cumartesi': 'Cumartesi', 'pazar': 'Pazar'
    }
    
    # Relative dates
    if date_str in ['tomorrow', 'yarın']:
        return 'Yarın'
    elif date_str in ['today', 'bugün']:
        return 'Bugün'
    elif date_str in ['next week', 'gelecek hafta']:
        return 'Gelecek hafta'
    elif 'kadar' in date_str:
        return date_str.title()
    
    # Direct day mapping
    if date_str in day_mapping:
        return day_mapping[date_str]
    
    return date_str.title()

def enhance_action_item(action_item: Dict) -> Dict:
    """Enhance action item with extracted entities"""
    text = action_item.get('text', '')
    
    # Extract entities
    persons = extract_persons(text)
    dates = extract_dates(text)
    times = extract_times(text)
    
    # Enhance the action item
    enhanced = action_item.copy()
    
    # Add assignee (first person found)
    if persons:
        enhanced['owner'] = persons[0]
        enhanced['assignees'] = persons
    
    # Add due date (first date found)
    if dates:
        normalized_date = normalize_date(dates[0])
        enhanced['due'] = normalized_date
        enhanced['all_dates'] = [normalize_date(d) for d in dates]
    
    # Add time if found
    if times:
        enhanced['time'] = times[0]
        enhanced['all_times'] = times
    
    # Set priority based on urgency keywords and explicit priority labels
    text_lower = text.lower()
    
    # Check for explicit priority labels first
    if any(pattern in text_lower for pattern in [
        'priority: high', 'öncelik: yüksek', 'priority: yüksek', 'öncelik: high',
        'high priority', 'yüksek öncelik', 'priority high', 'öncelik yüksek'
    ]):
        enhanced['priority'] = 'High'
    elif any(pattern in text_lower for pattern in [
        'priority: medium', 'öncelik: orta', 'priority: orta', 'öncelik: medium',
        'medium priority', 'orta öncelik', 'priority medium', 'öncelik orta'
    ]):
        enhanced['priority'] = 'Medium'
    elif any(pattern in text_lower for pattern in [
        'priority: low', 'öncelik: düşük', 'priority: düşük', 'öncelik: low',
        'low priority', 'düşük öncelik', 'priority low', 'öncelik düşük'
    ]):
        enhanced['priority'] = 'Low'
    # Check for urgency keywords
    elif any(keyword in text_lower for keyword in ['asap', 'urgent', 'acil', 'hemen', 'immediately', 'critical', 'kritik']):
        enhanced['priority'] = 'High'
    elif any(word in text_lower for word in ['tomorrow', 'yarın', 'today', 'bugün']):
        enhanced['priority'] = 'High'
    elif any(word in text_lower for word in ['week', 'hafta']):
        enhanced['priority'] = 'Medium'
    else:
        enhanced['priority'] = 'Medium'
    
    return enhanced

def enhance_decision_item(decision_item: Dict) -> Dict:
    """Enhance decision item with extracted entities"""
    text = decision_item.get('text', '')
    
    # Extract entities
    persons = extract_persons(text)
    dates = extract_dates(text)
    
    # Enhance the decision item
    enhanced = decision_item.copy()
    
    # Add stakeholders
    if persons:
        enhanced['stakeholders'] = persons
    
    # Add decision date
    if dates:
        enhanced['decision_date'] = normalize_date(dates[0])
    
    # Add decision type based on keywords
    if any(word in text.lower() for word in ['approved', 'onaylandı', 'kabul']):
        enhanced['decision_type'] = 'Approval'
    elif any(word in text.lower() for word in ['rejected', 'reddedildi', 'red']):
        enhanced['decision_type'] = 'Rejection'
    elif any(word in text.lower() for word in ['postponed', 'ertelendi', 'delayed']):
        enhanced['decision_type'] = 'Postponement'
    else:
        enhanced['decision_type'] = 'General'
    
    return enhanced
