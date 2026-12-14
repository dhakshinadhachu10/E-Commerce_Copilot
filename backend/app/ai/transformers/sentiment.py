from dataclasses import dataclass

from app.ai.preprocessing.tokenizer import tokenize

_POSITIVE_WORDS = frozenset(
    {
        "great", "good", "excellent", "amazing", "love", "loved", "comfortable",
        "durable", "fast", "best", "awesome", "soft", "waterproof", "reliable",
        "worth", "smooth", "perfect", "lightweight", "grippy", "crisp", "happy",
    }
)

_NEGATIVE_WORDS = frozenset(
    {
        "bad", "poor", "terrible", "hate", "hated", "broken", "cheap", "slow",
        "worst", "uncomfortable", "leaks", "tight", "heavy", "disappointed",
        "defective", "return", "waste", "noisy", "fragile",
    }
)


@dataclass
class SentimentResult:
    label: str
    score: float


def analyze_sentiment(text: str, rating: int | None = None) -> SentimentResult:
    """Analyze review sentiment from text polarity and optional star rating."""
    tokens = tokenize(text)
    pos = sum(1 for t in tokens if t in _POSITIVE_WORDS)
    neg = sum(1 for t in tokens if t in _NEGATIVE_WORDS)

    raw_score = 0.0
    if pos or neg:
        raw_score = (pos - neg) / (pos + neg)
    if rating is not None:
        rating_signal = (rating - 3) / 2.0
        raw_score = raw_score * 0.6 + rating_signal * 0.4 if (pos or neg) else rating_signal

    raw_score = round(max(-1.0, min(1.0, raw_score)), 2)
    if raw_score >= 0.2:
        return SentimentResult(label="positive", score=raw_score)
    if raw_score <= -0.2:
        return SentimentResult(label="negative", score=raw_score)
    return SentimentResult(label="neutral", score=raw_score)
