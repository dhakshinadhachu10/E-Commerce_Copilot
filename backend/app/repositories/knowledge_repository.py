from datetime import datetime, timezone
from typing import Any

from pymongo.asynchronous.database import AsyncDatabase


class KnowledgeRepository:
    def __init__(self, db: AsyncDatabase) -> None:
        self.collection = db["knowledge_chunks"]

    async def upsert_chunk(self, source_id: str, chunk_doc: dict[str, Any]) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        doc = {**chunk_doc, "source_id": source_id, "created_at": now}
        await self.collection.update_one(
            {"source_id": source_id, "title": doc.get("title", "")},
            {"$set": doc},
            upsert=True,
        )
        return doc

    async def list_chunks(self, limit: int = 500) -> list[dict[str, Any]]:
        cursor = self.collection.find({}).limit(limit)
        return await cursor.to_list()

    async def delete_by_source(self, source_id: str) -> int:
        result = await self.collection.delete_many({"source_id": source_id})
        return result.deleted_count
