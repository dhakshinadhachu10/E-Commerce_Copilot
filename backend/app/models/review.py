from datetime import datetime
from typing import Any, TypedDict


class ReviewDocument(TypedDict, total=False):
    _id: Any
    product_id: str
    user_id: str
    user_name: str
    rating: int
    title: str
    comment: str
    sentiment: str
    sentiment_score: float
    created_at: datetime
