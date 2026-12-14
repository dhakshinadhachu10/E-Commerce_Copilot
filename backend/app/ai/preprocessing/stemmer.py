_SUFFIXES = ("ingly", "edly", "ing", "ies", "ied", "ness", "ment", "tion", "able", "ible", "ly", "ed", "es", "s")


def stem_word(word: str) -> str:
    """Apply lightweight suffix stripping for English shopping terms."""
    w = word.lower().strip()
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return w[:-3] + "y"
    for suffix in _SUFFIXES:
        if w.endswith(suffix) and len(w) - len(suffix) >= 3:
            return w[: -len(suffix)]
    return w


def stem_tokens(tokens: list[str]) -> list[str]:
    return [stem_word(t) for t in tokens]
