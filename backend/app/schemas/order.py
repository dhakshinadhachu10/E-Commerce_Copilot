from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ShippingAddress(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    phone: str = Field(min_length=7, max_length=20)
    line1: str = Field(min_length=3, max_length=200)
    city: str = Field(min_length=2, max_length=80)
    state: str = Field(min_length=2, max_length=80)
    postal_code: str = Field(min_length=3, max_length=20)
    country: str = Field(default="India", max_length=60)


class OrderCreate(BaseModel):
    shipping_address: ShippingAddress
    payment_method: Literal["card", "upi", "cod"] = "card"
    payment_intent_id: str | None = None


class OrderItemOut(BaseModel):
    product_id: str
    title: str
    brand: str
    price: float
    quantity: int
    line_total: float


class OrderOut(BaseModel):
    id: str
    user_id: str
    items: list[OrderItemOut]
    shipping_address: ShippingAddress
    payment_method: str
    payment_status: str
    payment_intent_id: str | None = None
    subtotal: float
    shipping_fee: float
    tax: float
    total: float
    status: str
    created_at: datetime


class OrderList(BaseModel):
    items: list[OrderOut]
    total: int


class OrderStatusUpdate(BaseModel):
    status: Literal["pending", "confirmed", "packed", "shipped", "delivered", "cancelled"]
