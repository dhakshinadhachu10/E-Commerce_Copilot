from app.ai.agents.shopping_agent import ShoppingAgent
from app.ai.agents.tools import ShoppingTools
from app.ai.rag.retriever import RAGRetriever
from app.core.exceptions import AppError
from app.repositories.cart_repository import CartRepository
from app.repositories.chat_repository import ChatRepository
from app.repositories.knowledge_repository import KnowledgeRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.chat import (
    ChatAction,
    ChatProductSuggestion,
    ChatRequest,
    ChatResponse,
    ConversationDetail,
    ConversationOut,
    MessageOut,
)
from app.services.cart_service import CartService
from app.utils.object_id import to_object_id


def to_conversation_out(doc: dict) -> ConversationOut:
    return ConversationOut(
        id=str(doc["_id"]),
        title=doc.get("title", "Shopping Chat"),
        created_at=doc["created_at"],
        updated_at=doc["updated_at"],
    )


def to_message_out(doc: dict) -> MessageOut:
    raw_action = doc.get("pending_action")
    action = ChatAction(**raw_action) if raw_action else None
    products = [ChatProductSuggestion(**p) for p in doc.get("products", [])]
    return MessageOut(
        id=str(doc["_id"]),
        conversation_id=doc["conversation_id"],
        role=doc["role"],
        content=doc["content"],
        intent=doc.get("intent"),
        entities=doc.get("entities", {}),
        products=products,
        pending_action=action,
        feedback=doc.get("feedback"),
        created_at=doc["created_at"],
    )


class ChatService:
    def __init__(
        self,
        chat_repo: ChatRepository,
        product_repo: ProductRepository,
        cart_repo: CartRepository,
        knowledge_repo: KnowledgeRepository | None = None,
    ) -> None:
        self.chat_repo = chat_repo
        self.product_repo = product_repo
        self.cart_repo = cart_repo
        self.agent = ShoppingAgent(
            tools=ShoppingTools(product_repo=product_repo, cart_repo=cart_repo),
            retriever=RAGRetriever(knowledge_repo=knowledge_repo),
        )

    async def send_message(self, payload: ChatRequest, user_id: str | None = None) -> ChatResponse:
        conv_doc = None
        if payload.conversation_id:
            conv_oid = to_object_id(
                payload.conversation_id,
                error_code="CONVERSATION_NOT_FOUND",
                message="Conversation not found.",
            )
            conv_doc = await self.chat_repo.get_conversation(conv_oid)

        if conv_doc is None:
            title = payload.message.strip()[:48] or "Shopping Chat"
            conv_doc = await self.chat_repo.create_conversation(user_id=user_id, title=title)

        conv_id_str = str(conv_doc["_id"])
        history = await self.chat_repo.list_messages(conv_id_str, limit=20)

        user_msg_doc = await self.chat_repo.add_message(
            {
                "conversation_id": conv_id_str,
                "role": "user",
                "content": payload.message.strip(),
                "intent": None,
                "entities": {},
                "products": [],
                "pending_action": None,
                "feedback": None,
            }
        )

        result = await self.agent.run_turn(
            user_message=payload.message,
            user_id=user_id,
            history_messages=history,
        )

        assistant_msg_doc = await self.chat_repo.add_message(
            {
                "conversation_id": conv_id_str,
                "role": "assistant",
                "content": result.reply,
                "intent": result.intent,
                "entities": result.entities,
                "products": [
                    {
                        "id": p["id"],
                        "title": p["title"],
                        "brand": p["brand"],
                        "category": p["category"],
                        "price": p["price"],
                        "stock": p["stock"],
                        "rating": p.get("rating", 0.0),
                        "image_url": p.get("image_url", ""),
                        "reason": p.get("reason", ""),
                    }
                    for p in result.products
                ],
                "pending_action": result.pending_action,
                "feedback": None,
            }
        )
        await self.chat_repo.touch_conversation(conv_doc["_id"])

        return ChatResponse(
            conversation_id=conv_id_str,
            user_message=to_message_out(user_msg_doc),
            assistant_message=to_message_out(assistant_msg_doc),
        )

    async def list_conversations(self, user_id: str) -> list[ConversationOut]:
        docs = await self.chat_repo.list_conversations(user_id)
        return [to_conversation_out(d) for d in docs]

    async def get_conversation(self, conversation_id: str, user_id: str | None = None) -> ConversationDetail:
        oid = to_object_id(
            conversation_id,
            error_code="CONVERSATION_NOT_FOUND",
            message="Conversation not found.",
        )
        conv = await self.chat_repo.get_conversation(oid)
        if conv is None:
            raise AppError("CONVERSATION_NOT_FOUND", "Conversation not found.", status_code=404)
        if conv.get("user_id") and user_id and conv["user_id"] != user_id:
            raise AppError("FORBIDDEN", "Access denied to conversation.", status_code=403)
        messages = await self.chat_repo.list_messages(str(conv["_id"]))
        return ConversationDetail(
            conversation=to_conversation_out(conv),
            messages=[to_message_out(m) for m in messages],
        )

    async def record_feedback(self, message_id: str, feedback: str) -> MessageOut:
        oid = to_object_id(message_id, error_code="MESSAGE_NOT_FOUND", message="Message not found.")
        updated = await self.chat_repo.update_feedback(oid, feedback)
        if updated is None:
            raise AppError("MESSAGE_NOT_FOUND", "Message not found.", status_code=404)
        return to_message_out(updated)

    async def handle_action(self, message_id: str, confirm: bool, user_id: str | None) -> MessageOut:
        oid = to_object_id(message_id, error_code="MESSAGE_NOT_FOUND", message="Message not found.")
        msg = await self.chat_repo.get_message(oid)
        if msg is None or not msg.get("pending_action"):
            raise AppError("ACTION_NOT_FOUND", "No pending action found on this message.", status_code=404)

        action = msg["pending_action"]
        if confirm and action.get("type") == "add_to_cart":
            if not user_id:
                raise AppError("UNAUTHORIZED", "Please sign in to add items to your cart.", status_code=401)
            cart_service = CartService(self.cart_repo, self.product_repo)
            payload = action.get("payload", {})
            await cart_service.add_item(user_id, payload["product_id"], int(payload.get("quantity", 1)))

        new_status = "confirmed" if confirm else "dismissed"
        updated = await self.chat_repo.update_action_status(oid, new_status)
        if updated is None:
            raise AppError("MESSAGE_NOT_FOUND", "Message not found.", status_code=404)
        return to_message_out(updated)
