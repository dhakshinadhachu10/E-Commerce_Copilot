from datetime import datetime
from typing import Any, TypedDict


class UserDocument(TypedDict, total=False):
    _id: Any
    name: str
    email: str
    password_hash: str
    role: str
    is_active: bool
    wishlist: list[str]
    preferences: dict[str, Any]
    created_at: datetime
    updated_at: datetime
