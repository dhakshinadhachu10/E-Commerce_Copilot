from typing import Any

from bson import ObjectId
from pymongo import ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase


class BaseRepository:
    """Shared async MongoDB CRUD operations."""

    def __init__(self, db: AsyncDatabase, collection_name: str) -> None:
        self.db = db
        self.collection = db[collection_name]

    async def find_by_id(self, doc_id: ObjectId) -> dict[str, Any] | None:
        return await self.collection.find_one({"_id": doc_id})

    async def find_one(self, query: dict[str, Any]) -> dict[str, Any] | None:
        return await self.collection.find_one(query)

    async def find_many(
        self,
        query: dict[str, Any] | None = None,
        sort: list[tuple[str, int]] | None = None,
        skip: int = 0,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        cursor = self.collection.find(query or {})
        if sort:
            cursor = cursor.sort(sort)
        if skip:
            cursor = cursor.skip(skip)
        if limit:
            cursor = cursor.limit(limit)
        return await cursor.to_list()

    async def count(self, query: dict[str, Any] | None = None) -> int:
        return await self.collection.count_documents(query or {})

    async def insert_one(self, document: dict[str, Any]) -> dict[str, Any]:
        result = await self.collection.insert_one(document)
        created = await self.collection.find_one({"_id": result.inserted_id})
        return created if created is not None else {**document, "_id": result.inserted_id}

    async def update_one(self, doc_id: ObjectId, updates: dict[str, Any]) -> dict[str, Any] | None:
        return await self.collection.find_one_and_update(
            {"_id": doc_id},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    async def delete_one(self, doc_id: ObjectId) -> bool:
        result = await self.collection.delete_one({"_id": doc_id})
        return result.deleted_count > 0
