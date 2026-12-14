from datetime import datetime
from typing import Any, TypedDict


class ConversationDocument(TypedDict, total=False):
    _id: Any
    user_id: str | None
    title: str
    created_at: datetime
    updated_at: datetime
