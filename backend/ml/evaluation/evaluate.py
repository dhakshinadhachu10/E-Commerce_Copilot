"""Evaluate intent classification and NER extraction against the shopping benchmark."""

from app.ai.nlp.intent import classify_intent
from app.ai.nlp.ner import extract_entities


def evaluate_nlp(samples: list[dict]) -> dict[str, float]:
    total = max(len(samples), 1)
    intent_ok = sum(1 for s in samples if classify_intent(s["text"]).intent == s["intent"])
    ner_ok = sum(
        1
        for s in samples
        if all(extract_entities(s["text"]).get(k) == v for k, v in s.get("entities", {}).items())
    )
    return {
        "intent_accuracy": round(intent_ok / total, 4),
        "ner_exact_match": round(ner_ok / total, 4),
    }


if __name__ == "__main__":
    from ml.data_collection.download import RAW_SAMPLES

    print(evaluate_nlp(RAW_SAMPLES))
