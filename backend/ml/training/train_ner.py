"""NER training & gazetteer validation script for shopping entities."""

from app.ai.nlp.ner import KNOWN_BRANDS, KNOWN_CATEGORIES, extract_entities


def validate_ner_rules(samples: list[dict]) -> float:
    hits = 0
    for sample in samples:
        predicted = extract_entities(sample["text"])
        expected = sample.get("entities", {})
        if all(predicted.get(k) == v for k, v in expected.items()):
            hits += 1
    return round(hits / max(len(samples), 1), 4)


if __name__ == "__main__":
    from ml.data_collection.download import RAW_SAMPLES

    score = validate_ner_rules(RAW_SAMPLES)
    print(f"NER accuracy={score} (categories={len(KNOWN_CATEGORIES)}, brands={len(KNOWN_BRANDS)})")
