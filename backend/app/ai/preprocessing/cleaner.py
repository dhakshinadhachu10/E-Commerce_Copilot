import re
import unicodedata


def clean_text(text: str, lowercase: bool = True) -> str:
    """Normalize unicode, strip HTML/punctuation noise, and collapse whitespace."""
    if not text:
        return ""
    normalized = unicodedata.normalize("NFKC", text)
    no_html = re.sub(r"<[^>]+>", " ", normalized)
    if lowercase:
        no_html = no_html.lower()
    cleaned = re.sub(r"[^\w\s₹$.,-]", " ", no_html)
    return re.sub(r"\s+", " ", cleaned).strip()
