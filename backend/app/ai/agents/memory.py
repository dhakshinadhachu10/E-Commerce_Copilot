from typing import Any


class ConversationMemory:
    """Shapes recent conversation turns into a compact LLM-friendly history list."""

    def __init__(self, max_turns: int = 8) -> None:
        self.max_turns = max_turns

    def format_history(self, messages: list[dict[str, Any]]) -> list[dict[str, str]]:
        trimmed = messages[-self.max_turns :]
        return [
            {"role": m.get("role", "user"), "content": m.get("content", "")}
            for m in trimmed
            if m.get("content")
        ]
