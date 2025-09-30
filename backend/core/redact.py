import re

EMAIL_RE = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
PHONE_RE = r"\+?\d[\d \-()]{7,}\d"

def redact_pii(text: str) -> str:
    text = re.sub(EMAIL_RE, '[EMAIL]', text or '')
    text = re.sub(PHONE_RE, '[PHONE]', text)
    return text
