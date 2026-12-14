import uuid
from dataclasses import dataclass, field
from typing import Any

from app.ai.agents.memory import ConversationMemory
from app.ai.agents.tools import ShoppingTools
from app.ai.inference.predictor import predictor
from app.ai.llm.guardrails import sanitize_user_input
from app.ai.rag.generator import RAGGenerator
from app.ai.rag.retriever import RAGRetriever


@dataclass
class AgentTurnResult:
    reply: str
    intent: str
    entities: dict[str, Any] = field(default_factory=dict)
    products: list[dict[str, Any]] = field(default_factory=list)
    pending_action: dict[str, Any] | None = None


class ShoppingAgent:
    """Orchestrates NLP query understanding, RAG retrieval, catalog tools, and confirmable actions."""

    def __init__(
        self,
        tools: ShoppingTools,
        retriever: RAGRetriever,
        generator: RAGGenerator | None = None,
        memory: ConversationMemory | None = None,
    ) -> None:
        self.tools = tools
        self.retriever = retriever
        self.generator = generator or RAGGenerator()
        self.memory = memory or ConversationMemory()

    async def run_turn(
        self,
        user_message: str,
        user_id: str | None = None,
        history_messages: list[dict[str, Any]] | None = None,
    ) -> AgentTurnResult:
        clean_message = sanitize_user_input(user_message)
        parsed = predictor.predict(clean_message)

        products: list[dict[str, Any]] = []
        if parsed.intent not in ("greeting", "view_cart"):
            products = await self.tools.search_catalog(parsed, limit=4)

        snippets = await self.retriever.retrieve(clean_message, top_k=3)
        cart_summary = await self.tools.get_cart_summary(user_id) if parsed.intent == "view_cart" else None

        formatted_products = [
            {
                "id": str(p.get("_id", p.get("id", ""))),
                "title": p.get("title", ""),
                "brand": p.get("brand", ""),
                "category": p.get("category", ""),
                "price": float(p.get("price", 0)),
                "stock": int(p.get("stock", 0)),
                "rating": float(p.get("rating", 0)),
                "image_url": p.get("image_url", ""),
                "description": p.get("description", ""),
                "reason": self._build_reason(p, parsed.entities),
            }
            for p in products
        ]

        history = self.memory.format_history(history_messages or [])
        reply = await self.generator.generate_reply(
            user_message=clean_message,
            intent=parsed.intent,
            products=formatted_products,
            knowledge_snippets=snippets,
            history=history,
            cart_summary=cart_summary,
        )

        pending_action = None
        if parsed.intent == "add_to_cart" and formatted_products and formatted_products[0]["stock"] > 0:
            top = formatted_products[0]
            pending_action = {
                "action_id": uuid.uuid4().hex[:12],
                "type": "add_to_cart",
                "label": f"Add {top['title']} (₹{top['price']:,.0f}) to cart",
                "payload": {"product_id": top["id"], "quantity": 1},
                "status": "pending",
            }
        elif parsed.intent == "compare_products" and len(formatted_products) >= 2:
            pending_action = {
                "action_id": uuid.uuid4().hex[:12],
                "type": "compare_products",
                "label": "Open side-by-side comparison",
                "payload": {"product_ids": [p["id"] for p in formatted_products[:3]]},
                "status": "pending",
            }

        return AgentTurnResult(
            reply=reply,
            intent=parsed.intent,
            entities=parsed.entities,
            products=formatted_products,
            pending_action=pending_action,
        )

    @staticmethod
    def _build_reason(product: dict[str, Any], entities: dict[str, Any]) -> str:
        reasons: list[str] = []
        if entities.get("max_price") and float(product.get("price", 0)) <= float(entities["max_price"]):
            reasons.append(f"Within ₹{int(entities['max_price'])} budget")
        if entities.get("category") and (product.get("category") or "").lower() == entities["category"].lower():
            reasons.append(product["category"])
        if not reasons:
            reasons.append("Top catalog match")
        return " · ".join(reasons)
