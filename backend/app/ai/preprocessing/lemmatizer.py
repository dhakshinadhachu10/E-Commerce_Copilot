from app.ai.preprocessing.stemmer import stem_word

_LEMMA_MAP = {
    "shoes": "shoe",
    "sneakers": "sneaker",
    "boots": "boot",
    "earbuds": "earbud",
    "headphones": "headphone",
    "shirts": "shirt",
    "tshirts": "tshirt",
    "jackets": "jacket",
    "watches": "watch",
    "running": "run",
    "cheaper": "cheap",
    "cheapest": "cheap",
    "best": "good",
    "better": "good",
    "bought": "buy",
    "buying": "buy",
    "ordered": "order",
    "orders": "order",
    "reviews": "review",
    "ratings": "rating",
    "prices": "price",
}


def lemmatize_word(word: str) -> str:
    w = word.lower().strip()
    if w in _LEMMA_MAP:
        return _LEMMA_MAP[w]
    return stem_word(w)


def lemmatize_tokens(tokens: list[str]) -> list[str]:
    return [lemmatize_word(t) for t in tokens]
