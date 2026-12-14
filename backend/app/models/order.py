from datetime import datetime
from typing import Any, TypedDict


class OrderItemDocument(TypedDict):
    product_id: str
    title: str
    brand: str
    price: float
    quantity: int


class OrderDocument(TypedDict, total=False):
    _id: Any
    user_id: str
    items: list[OrderItemDocument]
    shipping_address: dict[str, str]
    payment_method: str
    payment_status: str
    payment_intent_id: str | None
    subtotal: float
    shipping_fee: float
    tax: float
    total: float
    status: str
    created_at: datetime
    updated_at: datetime
