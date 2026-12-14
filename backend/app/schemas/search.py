from typing import Any

from pydantic import BaseModel, Field

from app.schemas.product import ProductOut


class SemanticSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=300)
    limit: int = Field(default=10, ge=1, le=30)
    category: str | None = None
    max_price: float | None = Field(default=None, ge=0)


class SearchResultItem(BaseModel):
    product: ProductOut
    score: float
    matched_by: str = "hybrid"


class SemanticSearchResponse(BaseModel):
    query: str
    parsed_intent: str
    extracted_entities: dict[str, Any] = Field(default_factory=dict)
    items: list[SearchResultItem]


class RecommendationResponse(BaseModel):
    items: list[ProductOut]
    strategy: str = "hybrid"
