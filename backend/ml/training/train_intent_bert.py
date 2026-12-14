"""Fine-tuning entrypoint for transformer intent classification (with graceful dry-run check)."""

from app.ai.nlp.intent import classify_intent


def run_training_check(samples: list[dict]) -> dict[str, float]:
    correct = sum(1 for s in samples if classify_intent(s["text"]).intent == s["intent"])
    acc = round(correct / max(len(samples), 1), 4)
    return {"samples": float(len(samples)), "baseline_accuracy": acc}


if __name__ == "__main__":
    from ml.data_collection.download import RAW_SAMPLES

    print(run_training_check(RAW_SAMPLES))
