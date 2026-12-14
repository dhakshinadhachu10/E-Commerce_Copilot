import logging
from typing import Any

import httpx

from app.ai.llm.base import BaseLLMProvider
from app.ai.llm.prompts import SYSTEM_PROMPT, build_rag_prompt
from app.core.config import get_settings

logger = logging.getLogger(__name__)


class LocalGroundedLLMProvider(BaseLLMProvider):
    """Deterministic, catalog-grounded copilot synthesizer requiring no external API key."""

    async def generate(
        self,
        user_message: str,
        context: dict[str, Any],
        history: list[dict[str, str]] | None = None,
    ) -> str:
        intent = context.get("intent", "search_product")
        products = context.get("products", [])
        snippets = context.get("knowledge_snippets", [])
        cart_summary = context.get("cart_summary")

        if intent == "greeting":
            return (
                "Hi! I'm your Shopping Copilot. Ask me to find products by budget or category "
                "(e.g., \"waterproof trail shoes under 3000\"), compare items, answer product questions, "
                "or add something to your cart."
            )

        if intent == "view_cart" and cart_summary is not None:
            if cart_summary["item_count"] == 0:
                return "Your cart is currently empty. Tell me what you're looking for and I can recommend items!"
            return (
                f"You currently have {cart_summary['item_count']} item(s) in your cart "
                f"totaling ₹{cart_summary['subtotal']:,.0f}. You can review or checkout from your Cart page."
            )

        if intent == "compare_products" and len(products) >= 2:
            a, b = products[0], products[1]
            return (
                f"Here's a quick comparison:\n"
                f"• **{a['title']}** ({a['brand']}) — ₹{a['price']:,.0f}, {a['stock']} in stock. {a['description']}\n"
                f"• **{b['title']}** ({b['brand']}) — ₹{b['price']:,.0f}, {b['stock']} in stock. {b['description']}\n"
                f"You can also open the Compare page to inspect specifications side by side."
            )

        if intent == "add_to_cart" and products:
            top = products[0]
            if top.get("stock", 0) <= 0:
                return f"**{top['title']}** is currently out of stock. Let me know if you'd like an alternative!"
            return (
                f"I found **{top['title']}** by {top['brand']} for ₹{top['price']:,.0f}. "
                f"Please confirm below if you'd like me to add 1 unit to your cart."
            )

        if snippets and (intent == "product_qa" or not products):
            lead = snippets[0]
            if products:
                top = products[0]
                return f"{lead}\n\nRelevant item: **{top['title']}** (₹{top['price']:,.0f}, {top['stock']} in stock)."
            return lead

        if products:
            lines = [
                f"• **{p['title']}** ({p['brand']}) — ₹{p['price']:,.0f}"
                + (" (In stock)" if p.get("stock", 0) > 0 else " (Out of stock)")
                for p in products[:3]
            ]
            return "Here are the best matches from our catalog:\n" + "\n".join(lines)

        return (
            "I couldn't find an exact match in our current catalog. "
            "Try searching by category like Shoes, Electronics, or Clothing, or ask about shipping & returns."
        )


class OpenAICompatibleLLMProvider(BaseLLMProvider):
    """Calls an OpenAI-compatible Chat Completions endpoint with local fallback."""

    def __init__(self, api_key: str, model: str, base_url: str) -> None:
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.fallback = LocalGroundedLLMProvider()

    async def generate(
        self,
        user_message: str,
        context: dict[str, Any],
        history: list[dict[str, str]] | None = None,
    ) -> str:
        prompt = build_rag_prompt(
            user_message,
            context.get("products", []),
            context.get("knowledge_snippets", []),
        )
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in (history or [])[-6:]:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": prompt})

        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    json={"model": self.model, "messages": messages, "temperature": 0.3},
                )
                resp.raise_for_status()
                data = resp.json()
                return data["choices"][0]["message"]["content"].strip()
        except Exception as exc:
            logger.warning("External LLM call failed (%s); falling back to local provider.", type(exc).__name__)
            return await self.fallback.generate(user_message, context, history)


def get_llm_provider() -> BaseLLMProvider:
    settings = get_settings()
    if settings.llm_provider == "openai" and settings.llm_api_key:
        return OpenAICompatibleLLMProvider(
            api_key=settings.llm_api_key,
            model=settings.llm_model,
            base_url=settings.llm_base_url,
        )
    return LocalGroundedLLMProvider()
