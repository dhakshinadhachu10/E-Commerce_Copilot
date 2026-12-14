from typing import Any

from pydantic import BaseModel, Field


class UserOut(BaseModel):
    id: str
    name: str
    email: str
    role: str = "customer"
    is_active: bool = True
    wishlist: list[str] = Field(default_factory=list)
    preferences: dict[str, Any] = Field(default_factory=dict)


class UserUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=80)
    preferences: dict[str, Any] | None = None


class WishlistResponse(BaseModel):
    items: list[dict[str, Any]]
    product_ids: list[str]
