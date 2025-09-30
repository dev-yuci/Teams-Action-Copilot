import re

_SENT_END = re.compile(r'(?<=[.!?])\s+')

def split_sentences(text: str):
    """Very simple splitter good enough for TR/EN mixed text."""
    if not text:
        return []
    parts = _SENT_END.split(text.strip())
    return [p.strip() for p in parts if p.strip()]
