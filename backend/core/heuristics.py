import re
from typing import List, Dict

# Enhanced Turkish / English cue words for ACTION and DECISION with context awareness
ACTION_HINTS = re.compile(r"""(
    # English ACTION patterns - Basic commitments
    \bwill\b|\bshall\b|\bgoing\s+to\b|\bfollow\s*up\b|\bassign\b|\bsend\b|\bshare\b|\bprepare\b|\bdeliver\b|
    \bfix\b|\bimplement\b|\bplan\b|\bschedule\b|\bdue\b|\bdeadline\b|\btask\b|\baction\s+item\b|\btodo\b|
    \bresponsible\s+for\b|\btake\s+care\s+of\b|\bhandle\b|\bwork\s+on\b|\bcomplete\b|\bfinish\b|
    \bI'll\b|\bwe'll\b|\blet\s+me\b|\bI\s+need\s+to\b|\bwe\s+need\s+to\b|\bshould\s+do\b|
    
    # English ACTION patterns - Time-bound commitments
    \bby\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday|weekend|next\s+week|tomorrow|today|tonight)\b|
    \bby\s+the\s+end\s+of\s+(this\s+)?(week|month|quarter|year)\b|
    \bwithin\s+(\d+)\s+(days?|weeks?|months?)\b|
    \bby\s+(january|february|march|april|may|june|july|august|september|october|november|december)\s+\d{1,2}\b|
    \bbefore\s+(next\s+)?(meeting|call|review|deadline)\b|
    
    # English ACTION patterns - Advanced commitments
    \bcommit\s+to\b|\btake\s+ownership\b|\bown\s+this\b|\bmy\s+responsibility\b|\bI'm\s+on\s+it\b|
    \bfollow\s+through\b|\bmake\s+sure\b|\bensure\s+that\b|\bguarantee\b|\bpromise\s+to\b|
    \bdeliver\s+by\b|\bget\s+back\s+to\b|\bprovide\s+update\b|\bstatus\s+update\b|
    \baction\b|\bassignment\b|\btarget\s+date\b|\bmilestone\b|\bowner\b|\baccountable\b|
    
    # English ACTION patterns - Team assignments
    \b(john|sarah|mike|david|lisa|mary|james|robert|jennifer|emily)\s+(will|should|needs?\s+to|is\s+going\s+to)\b|
    \bassign\s+(this\s+)?to\b|\bhand\s+over\s+to\b|\bdelegate\s+to\b|
    
    # Turkish ACTION patterns - Basic commitments
    yapacağım|yapacağız|yaparım|yaparız|takip|takip\s+edeceğim|atayorum|atıyorum|ata(yaca|rım)|
    göndereceğim|gönder(eceğiz|irim)|paylaşacağım|paylaş(acağız|ırım)|hazırlayacağım|hazırla(yacağız|rım)|
    teslim|teslim\s+edeceğim|düzelteceğim|düzelt(eceğiz|irim)|uygulayacağım|uygula(yacağız|rım)|
    planlıyorum|planla(yacağız|rım)|
    
    # Turkish ACTION patterns - Time-bound commitments  
    (pazartesi|salı|çarşamba|perşembe|cuma|cumartesi|pazar).*kadar|
    (bu|gelecek)\s+(hafta|ay)\s+kadar|
    (\d+)\s+(gün|hafta|ay)\s+(içinde|kadar)|
    (ocak|şubat|mart|nisan|mayıs|haziran|temmuz|ağustos|eylül|ekim|kasım|aralık)\s+\d{1,2}.*kadar|
    
    # Turkish ACTION patterns - Advanced commitments
    sorumlu|sorumlusu|üstleneceğim|sahipleneceğim|garanti\s+ederim|
    son\s*tarih|hedef\s+tarih|teslim\s+tarihi|
    yapılacak|tamamlanacak|bitirilecek|gerçekleştirilecek|ele\s+alınacak|
    takip\s+edeceğim|kontrol\s+edeceğim|güncelleceğim
)""", re.I | re.X)

DECISION_HINTS = re.compile(r"""(
    # English DECISION patterns
    \bdecided\b|\bagreed\b|\bapproved\b|\bconsensus\b|\bfinalize\b|\bfinalized\b|\blocked\b|
    \bresolved\b|\bconcluded\b|\bdetermined\b|\bsettled\b|\bconfirmed\b|\baccepted\b|
    \bchosen\b|\bselected\b|\bpicked\b|\bvoted\b|\brunled\b|\bjudged\b|
    \bdecision\b|\bverdict\b|\bresolution\b|\bconclusion\b|\bagreement\b|
    \bwe\s+agree\b|\bteam\s+agrees\b|\beveryone\s+agrees\b|\ball\s+agree\b|
    
    # Turkish DECISION patterns
    karar.*verildi|karar.*alındı|uzlaştı|uzlaşıldı|uzlaşma\s+sağlandı|onaylandı|onay\s+verildi|
    nihai|kararlaştırıldı|kararlaştı|belirlen(di|miş)|tespit\s+edildi|
    kabul\s+edildi|reddedildi|seçildi|tercih\s+edildi|oylandı|oybirliği|
    sonuç|sonuca\s+varıldı|anlaşıldı|anlaşma\s+sağlandı|mutabık\s+kalındı|
    fikir\s+birliğine\s+varıldı|hemfikir|görüş\s+birliği
)""", re.I | re.X)


def extract_candidates(items: List[Dict]):
    """Extract action and decision candidates using simple, reliable heuristics"""
    actions, decisions = [], []
    
    for it in items:
        text = it.get('text', '').strip()
        
        # Skip empty or very short text
        if not text or len(text) < 15:
            continue
            
        # Skip obvious headers (simple check)
        if any(header in text.lower() for header in [
            'microsoft teams', 'toplantı transkripti', 'tarih:', 'saat:', 'platform:', 
            'katılımcı', 'agenda', 'özet', 'summary'
        ]):
            continue
        
        # Check for ACTION patterns
        if re.search(ACTION_HINTS, text):
            actions.append({
                'ts': it.get('ts', ''),
                'speaker': it.get('speaker', ''),
                'text': text,
                'line': it.get('line', 0),
                'evidence': text
            })
        
        # Check for DECISION patterns  
        if re.search(DECISION_HINTS, text):
            decisions.append({
                'ts': it.get('ts', ''),
                'speaker': it.get('speaker', ''),
                'text': text,
                'line': it.get('line', 0),
                'evidence': text
            })
    
    return actions, decisions
