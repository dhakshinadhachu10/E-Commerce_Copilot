from typing import Any

from app.ai.llm.guardrails import sanitize_assistant_output
from app.ai.llm.provider import get_llm_provider


class RAGGenerator:
    """Generates grounded assistant replies from retrieved catalog and policy context."""

    async def generate_reply(
        self,
        user_message: str,
        intent: str,
        products: list[dict[str, Any]],
        knowledge_snippets: list[str],
        history: list[dict[str, str]] | None = None,
        cart_summary: dict[str, Any] | None = None,
    ) -> str:
        provider = get_llm_provider()
        raw = await provider.generate(
            user_message=user_message,
            context={
                "intent": intent,
                "products": products,
                "knowledge_snippets": knowledge_snippets,
                "cart_summary": cart_summary,
            },
            history=history,
        )
        return sanitize_assistant_output(raw)
