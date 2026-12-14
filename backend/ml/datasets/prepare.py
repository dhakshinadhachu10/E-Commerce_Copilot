"""Split raw shopping dataset into train and validation JSONL files."""

import json
from pathlib import Path


def prepare_splits(input_path: Path, output_dir: Path, train_ratio: float = 0.8) -> tuple[int, int]:
    samples = json.loads(input_path.read_text(encoding="utf-8"))
    split_idx = max(1, int(len(samples) * train_ratio))
    train, val = samples[:split_idx], samples[split_idx:]
    output_dir.mkdir(parents=True, exist_ok=True)

    for name, rows in (("train.jsonl", train), ("val.jsonl", val)):
        lines = [json.dumps(r) for r in rows]
        (output_dir / name).write_text("\n".join(lines), encoding="utf-8")
    return len(train), len(val)


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    raw = base / "raw_samples.json"
    if not raw.exists():
        from ml.data_collection.download import download_dataset

        download_dataset(raw)
    tr, va = prepare_splits(raw, base)
    print(f"Prepared train={tr}, val={va}")
