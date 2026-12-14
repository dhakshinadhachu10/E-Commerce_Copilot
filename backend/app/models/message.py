from datetime import datetime
from typing import Any, TypedDict


class MessageDocument(TypedDict, total=False):
    _id: Any
    conversation_id: str
    role: str
    content: str
    intent: str | None
    entities: dict[str, Any]
    products: list[dict[str, Any]]
    pending_action: dict[str, Any] | None
    feedback: str | None
    created_at: datetime
