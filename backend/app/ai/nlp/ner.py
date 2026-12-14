import re
from typing import Any

KNOWN_CATEGORIES = ("shoes", "electronics", "clothing", "accessories", "fitness", "home")
KNOWN_BRANDS = ("stride", "sonic", "pulse", "loom", "aero", "urban")


def extract_entities(text: str) -> dict[str, Any]:
    """Extract shopping entities such as price bounds, category, brand, and attributes."""
    lowered = (text or "").lower()
    entities: dict[str, Any] = {}

    under_match = re.search(r"(?:under|below|less than|max|upto|up to|<=?)\s*(?:rs\.?|inr|₹|\$)?\s*(\d[\d,]*)", lowered)
    if under_match:
        entities["max_price"] = float(under_match.group(1).replace(",", ""))

    over_match = re.search(r"(?:above|over|more than|min|at least|>=?)\s*(?:rs\.?|inr|₹|\$)?\s*(\d[\d,]*)", lowered)
    if over_match:
        entities["min_price"] = float(over_match.group(1).replace(",", ""))

    for category in KNOWN_CATEGORIES:
        if re.search(rf"\b{re.escape(category)}\b", lowered):
            entities["category"] = category.capitalize()
            break

    if "category" not in entities:
        if any(w in lowered for w in ("sneaker", "sneakers", "shoe", "footwear", "trail")):
            entities["category"] = "Shoes"
        elif any(w in lowered for w in ("earbud", "earbuds", "smartwatch", "band", "headphone", "audio")):
            entities["category"] = "Electronics"
        elif any(w in lowered for w in ("shirt", "t-shirt", "jacket", "hoodie", "apparel")):
            entities["category"] = "Clothing"

    for brand in KNOWN_BRANDS:
        if re.search(rf"\b{re.escape(brand)}\b", lowered):
            entities["brand"] = brand.capitalize()
            break

    attributes = [
        attr
        for attr in ("waterproof", "wireless", "lightweight", "cotton", "smart", "packable", "grippy")
        if attr in lowered
    ]
    if attributes:
        entities["attributes"] = attributes

    return entities
