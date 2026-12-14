"""Collect thumbs-up/down copilot interaction logs into an evaluation dataset."""

import json
from pathlib import Path
from typing import Any


def export_feedback_records(messages: list[dict[str, Any]], output_path: Path) -> int:
    records = [
        {
            "content": m.get("content", ""),
            "intent": m.get("intent"),
            "feedback": m.get("feedback"),
        }
        for m in messages
        if m.get("feedback") in ("up", "down")
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    return len(records)


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "datasets" / "feedback_export.json"
    count = export_feedback_records([], dest)
    print(f"Exported {count} feedback records to {dest}")
