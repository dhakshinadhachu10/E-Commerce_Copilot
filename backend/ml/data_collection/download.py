"""Download or generate synthetic shopping copilot datasets for local ML training."""

import json
from pathlib import Path

RAW_SAMPLES = [
    {"text": "find waterproof trail shoes under 3000", "intent": "search_product", "entities": {"category": "Shoes", "max_price": 3000}},
    {"text": "show me wireless earbuds", "intent": "search_product", "entities": {"category": "Electronics"}},
    {"text": "compare TrailRun Waterproof Shoe vs CityWalk Sneaker", "intent": "compare_products", "entities": {"category": "Shoes"}},
    {"text": "add Cotton Crew T-Shirt to my cart", "intent": "add_to_cart", "entities": {"category": "Clothing"}},
    {"text": "what is in my cart", "intent": "view_cart", "entities": {}},
    {"text": "where is my order", "intent": "track_order", "entities": {}},
    {"text": "recommend a gift under 2500", "intent": "recommend", "entities": {"max_price": 2500}},
    {"text": "what is your return policy", "intent": "product_qa", "entities": {}},
    {"text": "hi there", "intent": "greeting", "entities": {}},
]


def download_dataset(output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(RAW_SAMPLES, indent=2), encoding="utf-8")
    return output_path


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "datasets" / "raw_samples.json"
    print(f"Saved {len(RAW_SAMPLES)} samples to {download_dataset(dest)}")
