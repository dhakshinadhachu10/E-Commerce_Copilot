"""Build sparse token frequency and dense embedding features for training samples."""

import json
from pathlib import Path

from app.ai.embeddings.embedder import embed_text
from app.ai.preprocessing.tokenizer import tokenize


def featurize_sample(sample: dict) -> dict:
    tokens = tokenize(sample.get("text", ""), remove_stopwords=True)
    return {
        "text": sample.get("text", ""),
        "tokens": tokens,
        "embedding": embed_text(sample.get("text", "")),
        "intent": sample.get("intent", "general"),
    }


def build_feature_file(input_jsonl: Path, output_jsonl: Path) -> int:
    rows = [json.loads(line) for line in input_jsonl.read_text(encoding="utf-8").splitlines() if line.strip()]
    features = [featurize_sample(r) for r in rows]
    output_jsonl.parent.mkdir(parents=True, exist_ok=True)
    output_jsonl.write_text("\n".join(json.dumps(f) for f in features), encoding="utf-8")
    return len(features)
