from datetime import datetime
from typing import Any, TypedDict


class CartItemDocument(TypedDict):
    product_id: str
    quantity: int


class CartDocument(TypedDict, total=False):
    _id: Any
    user_id: str
    items: list[CartItemDocument]
    updated_at: datetime
