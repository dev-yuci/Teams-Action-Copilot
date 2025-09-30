from typing import List, Dict
from io import BytesIO
import re

try:
    from docx import Document  # python-docx
except Exception:
    Document = None

VTT_TS = re.compile(r"""(?P<from>\d{2}:\d{2}:\d{2}\.\d{3})\s+-->\s+(?P<to>\d{2}:\d{2}:\d{2}\.\d{3})""")


def parse_vtt(file_bytes: bytes) -> List[Dict]:
    """Parse a minimal .vtt transcript into items with timestamp and text.
    Returns a list of {ts, speaker, text, line}
    """
    text = file_bytes.decode('utf-8', errors='ignore')
    lines = [l.rstrip('\n') for l in text.splitlines()]
    items = []
    i = 0
    line_no = 0
    while i < len(lines):
        m = VTT_TS.search(lines[i])
        if m and i + 1 < len(lines):
            # Next line might be 'Speaker: text' or just text
            raw = lines[i+1].strip()
            ts = m.group('from')[:5]  # mm:ss for brevity
            spk = ''
            msg = raw
            if ':' in raw:
                parts = raw.split(':', 1)
                if len(parts[0].split()) <= 3:  # likely a speaker name
                    spk = parts[0].strip()
                    msg = parts[1].strip()
            items.append({'ts': ts, 'speaker': spk, 'text': msg, 'line': line_no})
            i += 2
            line_no += 1
        else:
            i += 1
    return items


def parse_docx(file_bytes: bytes) -> List[Dict]:
    """Parse a basic .docx transcript exported by Teams. We look for 'Speaker 00:06: text'
    Returns a list of {ts, speaker, text, line}
    """
    if Document is None:
        raise RuntimeError('python-docx is required to read .docx')
    bio = BytesIO(file_bytes)
    doc = Document(bio)
    items = []
    line_no = 0
    # Pattern for format: "10:00:49 – Yusuf Aytaş: Assignment: Data maskeleme..."
    pat = re.compile(r'(?P<ts>\d{1,2}:\d{2}(?::\d{2})?)\s*[–\-]\s*(?P<spk>[^:]+?):\s*(?P<txt>.*)')
    # Fallback pattern for format: "Yusuf Aytaş 10:00: Assignment..."  
    pat_fallback = re.compile(r'(?P<spk>[^\d:]{1,40})\s+(?P<ts>\d{1,2}[:\.]\d{2})(?:[:\.]\d{2})?\s*[:\-]?\s*(?P<txt>.*)')
    for p in doc.paragraphs:
        t = p.text.strip()
        if not t:
            continue
        m = pat.match(t)
        if not m:
            m = pat_fallback.match(t)  # Try fallback pattern
            
        if m:
            ts = m.group('ts')
            spk = m.group('spk').strip()
            txt = m.group('txt').strip()
            items.append({'ts': ts, 'speaker': spk, 'text': txt, 'line': line_no})
            line_no += 1
        else:
            # fallback: treat as text with unknown ts/speaker
            items.append({'ts': '', 'speaker': '', 'text': t, 'line': line_no})
            line_no += 1
    return items
