from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING
from pymongo.asynchronous.database import AsyncDatabase

from app.repositories.base_repository import BaseRepository


class ReviewRepository(BaseRepository):
    def __init__(self, db: AsyncDatabase) -> None:
        super().__init__(db, "reviews")

    async def create(self, review_doc: dict[str, Any]) -> dict[str, Any]:
        doc = {**review_doc, "created_at": datetime.now(timezone.utc)}
        return await self.insert_one(doc)

    async def list_by_product(self, product_id: str, limit: int = 50) -> list[dict[str, Any]]:
        return await self.find_many({"product_id": product_id}, sort=[("created_at", DESCENDING)], limit=limit)

    async def find_by_user_and_product(self, user_id: str, product_id: str) -> dict[str, Any] | None:
        return await self.find_one({"user_id": user_id, "product_id": product_id})

    async def delete_by_id(self, review_id: ObjectId) -> bool:
        return await self.delete_one(review_id)
