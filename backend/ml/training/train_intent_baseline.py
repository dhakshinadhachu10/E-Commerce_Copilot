"""Train a lightweight Naive Bayes / centroid intent classifier baseline."""

import json
from collections import defaultdict
from pathlib import Path

from app.ai.preprocessing.tokenizer import tokenize


def train_intent_centroid_model(samples: list[dict]) -> dict[str, dict[str, int]]:
    class_token_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for item in samples:
        intent = item.get("intent", "general")
        for tok in tokenize(item.get("text", ""), remove_stopwords=True):
            class_token_counts[intent][tok] += 1
    return {intent: dict(counts) for intent, counts in class_token_counts.items()}


if __name__ == "__main__":
    from ml.data_collection.download import RAW_SAMPLES

    model = train_intent_centroid_model(RAW_SAMPLES)
    out = Path(__file__).resolve().parents[1] / "datasets" / "intent_baseline.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(model, indent=2), encoding="utf-8")
    print(f"Trained intent baseline for {len(model)} classes -> {out}")
