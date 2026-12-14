from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    conversation_id: str | None = None


class ChatAction(BaseModel):
    action_id: str
    type: Literal["add_to_cart", "compare_products", "navigate"]
    label: str
    payload: dict[str, Any] = Field(default_factory=dict)
    status: Literal["pending", "confirmed", "dismissed"] = "pending"


class ChatProductSuggestion(BaseModel):
    id: str
    title: str
    brand: str
    category: str
    price: float
    stock: int
    rating: float = 0.0
    image_url: str = ""
    reason: str = ""


class MessageOut(BaseModel):
    id: str
    conversation_id: str
    role: Literal["user", "assistant"]
    content: str
    intent: str | None = None
    entities: dict[str, Any] = Field(default_factory=dict)
    products: list[ChatProductSuggestion] = Field(default_factory=list)
    pending_action: ChatAction | None = None
    feedback: Literal["up", "down"] | None = None
    created_at: datetime


class ChatResponse(BaseModel):
    conversation_id: str
    user_message: MessageOut
    assistant_message: MessageOut


class ConversationOut(BaseModel):
    id: str
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationDetail(BaseModel):
    conversation: ConversationOut
    messages: list[MessageOut]


class FeedbackRequest(BaseModel):
    feedback: Literal["up", "down"]


class ConfirmActionRequest(BaseModel):
    confirm: bool = True
