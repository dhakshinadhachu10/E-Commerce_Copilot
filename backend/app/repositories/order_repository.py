from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo import DESCENDING
from pymongo.asynchronous.database import AsyncDatabase

from app.repositories.base_repository import BaseRepository


class OrderRepository(BaseRepository):
    def __init__(self, db: AsyncDatabase) -> None:
        super().__init__(db, "orders")

    async def create(self, order_doc: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {**order_doc, "created_at": now, "updated_at": now}
        return await self.insert_one(doc)

    async def list_by_user(self, user_id: str, skip: int = 0, limit: int = 20) -> tuple[list[dict], int]:
        query = {"user_id": user_id}
        total = await self.count(query)
        items = await self.find_many(query, sort=[("created_at", DESCENDING)], skip=skip, limit=limit)
        return items, total

    async def list_all(self, skip: int = 0, limit: int = 50) -> tuple[list[dict], int]:
        total = await self.count({})
        items = await self.find_many({}, sort=[("created_at", DESCENDING)], skip=skip, limit=limit)
        return items, total

    async def update_status(self, order_id: ObjectId, status: str) -> dict[str, Any] | None:
        return await self.update_one(order_id, {"status": status, "updated_at": datetime.now(timezone.utc)})

    async def update_payment(self, order_id: ObjectId, payment_status: str, payment_intent_id: str | None = None) -> dict[str, Any] | None:
        updates: dict[str, Any] = {"payment_status": payment_status, "updated_at": datetime.now(timezone.utc)}
        if payment_intent_id is not None:
            updates["payment_intent_id"] = payment_intent_id
        return await self.update_one(order_id, updates)
