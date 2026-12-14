from datetime import datetime

from pydantic import BaseModel, Field


class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    title: str = Field(default="", max_length=120)
    comment: str = Field(min_length=3, max_length=1500)


class ReviewOut(BaseModel):
    id: str
    product_id: str
    user_id: str
    user_name: str
    rating: int
    title: str
    comment: str
    sentiment: str = "neutral"
    sentiment_score: float = 0.0
    created_at: datetime


class ReviewSummaryOut(BaseModel):
    product_id: str
    average_rating: float
    total_reviews: int
    rating_distribution: dict[str, int]
    sentiment_breakdown: dict[str, int]


class ReviewListOut(BaseModel):
    items: list[ReviewOut]
    summary: ReviewSummaryOut
