from dataclasses import dataclass

from app.ai.preprocessing.tokenizer import tokenize


@dataclass
class IntentPrediction:
    intent: str
    confidence: float


_INTENT_KEYWORDS: dict[str, tuple[str, ...]] = {
    "greeting": ("hi", "hello", "hey", "good morning", "good evening", "help"),
    "add_to_cart": ("add to cart", "add to bag", "buy", "put in cart", "order this"),
    "view_cart": ("my cart", "show cart", "what is in my cart", "view bag", "checkout"),
    "track_order": ("track order", "my orders", "order status", "where is my order", "delivery status"),
    "compare_products": ("compare", "vs", "versus", "difference between", "which is better"),
    "recommend": ("recommend", "suggest", "gift", "best", "top rated", "similar to"),
    "product_qa": ("waterproof", "battery", "warranty", "material", "spec", "specs", "stock", "available", "return policy", "shipping"),
    "search_product": ("find", "search", "show", "under", "below", "shoe", "shoes", "sneaker", "earbuds", "jacket", "shirt", "electronics", "clothing"),
}


def classify_intent(text: str) -> IntentPrediction:
    """Classify a shopper query into one of the supported shopping copilot intents."""
    lowered = (text or "").lower().strip()
    if not lowered:
        return IntentPrediction(intent="general", confidence=0.5)

    scores: dict[str, int] = {}
    tokens = set(tokenize(lowered))

    for intent, keywords in _INTENT_KEYWORDS.items():
        score = 0
        for kw in keywords:
            if " " in kw:
                if kw in lowered:
                    score += 3
            elif kw in tokens or kw in lowered:
                score += 2
        if score > 0:
            scores[intent] = score

    if not scores:
        return IntentPrediction(intent="search_product", confidence=0.55)

    best_intent = max(scores, key=lambda k: scores[k])
    total = sum(scores.values())
    confidence = round(min(0.98, 0.5 + (scores[best_intent] / max(total, 1)) * 0.45), 2)
    return IntentPrediction(intent=best_intent, confidence=confidence)
