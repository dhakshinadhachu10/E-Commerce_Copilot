from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo import ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase

from app.repositories.base_repository import BaseRepository


class UserRepository(BaseRepository):
    def __init__(self, db: AsyncDatabase) -> None:
        super().__init__(db, "users")

    async def get_by_id(self, user_id: ObjectId) -> dict[str, Any] | None:
        return await self.find_by_id(user_id)

    async def get_by_email(self, email: str) -> dict[str, Any] | None:
        return await self.find_one({"email": email.strip().lower()})

    async def create(self, user_doc: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {
            **user_doc,
            "email": user_doc["email"].strip().lower(),
            "wishlist": user_doc.get("wishlist", []),
            "preferences": user_doc.get("preferences", {}),
            "is_active": user_doc.get("is_active", True),
            "created_at": now,
            "updated_at": now,
        }
        return await self.insert_one(doc)

    async def update_profile(self, user_id: ObjectId, updates: dict[str, Any]) -> dict[str, Any] | None:
        updates["updated_at"] = datetime.now(timezone.utc)
        return await self.update_one(user_id, updates)

    async def add_to_wishlist(self, user_id: ObjectId, product_id: str) -> dict[str, Any] | None:
        return await self.collection.find_one_and_update(
            {"_id": user_id},
            {"$addToSet": {"wishlist": product_id}, "$set": {"updated_at": datetime.now(timezone.utc)}},
            return_document=ReturnDocument.AFTER,
        )

    async def remove_from_wishlist(self, user_id: ObjectId, product_id: str) -> dict[str, Any] | None:
        return await self.collection.find_one_and_update(
            {"_id": user_id},
            {"$pull": {"wishlist": product_id}, "$set": {"updated_at": datetime.now(timezone.utc)}},
            return_document=ReturnDocument.AFTER,
        )
