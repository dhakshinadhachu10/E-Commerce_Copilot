import re

from app.ai.preprocessing.cleaner import clean_text

STOP_WORDS = frozenset(
    {
        "a", "an", "the", "and", "or", "for", "of", "to", "in", "on", "with",
        "is", "are", "was", "were", "be", "me", "my", "i", "please", "can",
        "you", "show", "find", "looking", "want", "need", "some", "any",
    }
)


def tokenize(text: str, remove_stopwords: bool = False) -> list[str]:
    """Tokenize cleaned text into word tokens."""
    cleaned = clean_text(text, lowercase=True)
    tokens = re.findall(r"[a-z0-9]+", cleaned)
    if remove_stopwords:
        return [t for t in tokens if t not in STOP_WORDS]
    return tokens
