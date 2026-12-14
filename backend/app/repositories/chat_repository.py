from datetime import datetime, timezone
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING, ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase


class ChatRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self.conversations = db["conversations"]
        self.messages = db["messages"]

    async def create_conversation(self, user_id: str | None, title: str = "Shopping Chat") -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {
            "user_id": user_id,
            "title": title,
            "created_at": now,
            "updated_at": now,
        }
        result = await self.conversations.insert_one(doc)
        created = await self.conversations.find_one({"_id": result.inserted_id})
        return created if created is not None else {**doc, "_id": result.inserted_id}

    async def get_conversation(self, conversation_id: ObjectId) -> dict[str, Any] | None:
        return await self.conversations.find_one({"_id": conversation_id})

    async def list_conversations(self, user_id: str, limit: int = 20) -> list[dict[str, Any]]:
        cursor = self.conversations.find({"user_id": user_id}).sort("updated_at", DESCENDING).limit(limit)
        return await cursor.to_list()

    async def touch_conversation(self, conversation_id: ObjectId, title: str | None = None) -> None:
        updates: dict[str, Any] = {"updated_at": datetime.now(timezone.utc)}
        if title:
            updates["title"] = title
        await self.conversations.update_one({"_id": conversation_id}, {"$set": updates})

    async def add_message(self, message_doc: dict[str, Any]) -> dict[str, Any]:
        doc = {**message_doc, "created_at": datetime.now(timezone.utc)}
        result = await self.messages.insert_one(doc)
        created = await self.messages.find_one({"_id": result.inserted_id})
        return created if created is not None else {**doc, "_id": result.inserted_id}

    async def list_messages(self, conversation_id: str, limit: int = 50) -> list[dict[str, Any]]:
        cursor = self.messages.find({"conversation_id": conversation_id}).sort("created_at", ASCENDING).limit(limit)
        return await cursor.to_list()

    async def get_message(self, message_id: ObjectId) -> dict[str, Any] | None:
        return await self.messages.find_one({"_id": message_id})

    async def update_feedback(self, message_id: ObjectId, feedback: str) -> dict[str, Any] | None:
        return await self.messages.find_one_and_update(
            {"_id": message_id},
            {"$set": {"feedback": feedback}},
            return_document=ReturnDocument.AFTER,
        )

    async def update_action_status(self, message_id: ObjectId, status: str) -> dict[str, Any] | None:
        return await self.messages.find_one_and_update(
            {"_id": message_id, "pending_action": {"$ne": None}},
            {"$set": {"pending_action.status": status}},
            return_document=ReturnDocument.AFTER,
        )
