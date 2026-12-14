from datetime import datetime, timezone
from typing import Any

from pymongo import ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase


class CartRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self.collection = db["carts"]

    async def get_by_user_id(self, user_id: str) -> dict[str, Any] | None:
        return await self.collection.find_one({"user_id": user_id})

    async def save_items(self, user_id: str, items: list[dict[str, Any]]) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = await self.collection.find_one_and_update(
            {"user_id": user_id},
            {"$set": {"user_id": user_id, "items": items, "updated_at": now}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        return doc or {"user_id": user_id, "items": items, "updated_at": now}

    async def clear(self, user_id: str) -> None:
        await self.save_items(user_id, [])
