from abc import ABC, abstractmethod
from typing import Any


class BaseLLMProvider(ABC):
    """Abstract interface for shopping copilot LLM backends."""

    @abstractmethod
    async def generate(
        self,
        user_message: str,
        context: dict[str, Any],
        history: list[dict[str, str]] | None = None,
    ) -> str:
        raise NotImplementedError
