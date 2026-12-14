import re
from dataclasses import dataclass, field
from typing import Any

from app.ai.nlp.intent import classify_intent
from app.ai.nlp.ner import extract_entities
from app.ai.preprocessing.lemmatizer import lemmatize_tokens
from app.ai.preprocessing.tokenizer import tokenize


@dataclass
class ParsedQuery:
    raw_query: str
    intent: str
    confidence: float
    entities: dict[str, Any] = field(default_factory=dict)
    keywords: list[str] = field(default_factory=list)
    search_terms: str = ""


def parse_shopping_query(query: str) -> ParsedQuery:
    """Parse raw natural-language query into structured intent, entities, and keywords."""
    intent_pred = classify_intent(query)
    entities = extract_entities(query)

    stripped = re.sub(
        r"(?:under|below|less than|above|over|more than|max|min|upto|up to)\s*(?:rs\.?|inr|₹|\$)?\s*\d[\d,]*",
        " ",
        query.lower(),
    )
    tokens = tokenize(stripped, remove_stopwords=True)
    keywords = list(dict.fromkeys(lemmatize_tokens(tokens)))

    return ParsedQuery(
        raw_query=query,
        intent=intent_pred.intent,
        confidence=intent_pred.confidence,
        entities=entities,
        keywords=keywords,
        search_terms=" ".join(keywords),
    )
