from typing import Any

from pydantic import BaseModel, Field


class ProductOut(BaseModel):
    id: str
    title: str
    description: str
    brand: str
    category: str
    price: float = Field(ge=0)
    stock: int = Field(ge=0)
    image_url: str = ""
    tags: list[str] = Field(default_factory=list)
    specs: dict[str, Any] = Field(default_factory=dict)
    rating: float = 0.0
    review_count: int = 0


class ProductCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    description: str = Field(min_length=2, max_length=2000)
    brand: str = Field(min_length=1, max_length=80)
    category: str = Field(min_length=1, max_length=80)
    price: float = Field(ge=0)
    stock: int = Field(ge=0)
    image_url: str = ""
    tags: list[str] = Field(default_factory=list)
    specs: dict[str, Any] = Field(default_factory=dict)


class ProductUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = Field(default=None, min_length=2, max_length=2000)
    brand: str | None = Field(default=None, min_length=1, max_length=80)
    category: str | None = Field(default=None, min_length=1, max_length=80)
    price: float | None = Field(default=None, ge=0)
    stock: int | None = Field(default=None, ge=0)
    image_url: str | None = None
    tags: list[str] | None = None
    specs: dict[str, Any] | None = None


class ProductList(BaseModel):
    items: list[ProductOut]
    total: int
    page: int
    page_size: int


class CategoryOut(BaseModel):
    name: str
    count: int
