from typing import Any, TypedDict


class ProductDocument(TypedDict, total=False):
    _id: Any
    title: str
    description: str
    brand: str
    category: str
    price: float
    stock: int
    image_url: str
    tags: list[str]
    specs: dict[str, Any]
    rating: float
    review_count: int
    embedding: list[float]
