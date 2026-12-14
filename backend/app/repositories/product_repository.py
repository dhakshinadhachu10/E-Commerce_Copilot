import re
from typing import Any

from bson import ObjectId
from pymongo import ASCENDING, DESCENDING, ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase


class ProductRepository:
    def __init__(self, db: AsyncDatabase):
        self.collection = db["products"]

    async def search(self, q: str | None, skip: int, limit: int) -> tuple[list[dict], int]:
        return await self.search_filtered(q=q, skip=skip, limit=limit)

    async def search_filtered(
        self,
        q: str | None = None,
        category: str | None = None,
        brand: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        sort_by: str = "title_asc",
        skip: int = 0,
        limit: int = 12,
    ) -> tuple[list[dict], int]:
        filters: list[dict[str, Any]] = []
        if q:
            pattern = {"$regex": re.escape(q), "$options": "i"}
            filters.append({"$or": [{"title": pattern}, {"brand": pattern}, {"category": pattern}, {"description": pattern}, {"tags": pattern}]})
        if category:
            filters.append({"category": {"$regex": f"^{re.escape(category)}$", "$options": "i"}})
        if brand:
            filters.append({"brand": {"$regex": f"^{re.escape(brand)}$", "$options": "i"}})
        price_filter: dict[str, Any] = {}
        if min_price is not None:
            price_filter["$gte"] = min_price
        if max_price is not None:
            price_filter["$lte"] = max_price
        if price_filter:
            filters.append({"price": price_filter})

        query: dict[str, Any] = {"$and": filters} if filters else {}

        sort_map = {
            "title_asc": [("title", ASCENDING)],
            "price_asc": [("price", ASCENDING)],
            "price_desc": [("price", DESCENDING)],
            "rating_desc": [("rating", DESCENDING), ("title", ASCENDING)],
        }
        sort_spec = sort_map.get(sort_by, [("title", ASCENDING)])

        total = await self.collection.count_documents(query)
        cursor = self.collection.find(query).sort(sort_spec).skip(skip).limit(limit)
        return await cursor.to_list(), total

    async def get_by_id(self, product_id: ObjectId) -> dict | None:
        return await self.collection.find_one({"_id": product_id})

    async def get_many_by_ids(self, product_ids: list[ObjectId]) -> list[dict]:
        if not product_ids:
            return []
        cursor = self.collection.find({"_id": {"$in": product_ids}})
        return await cursor.to_list()

    async def list_all(self, limit: int = 200) -> list[dict]:
        cursor = self.collection.find({}).limit(limit)
        return await cursor.to_list()

    async def list_categories(self) -> list[dict]:
        pipeline = [
            {"$group": {"_id": "$category", "count": {"$sum": 1}}},
            {"$sort": {"_id": 1}},
        ]
        cursor = await self.collection.aggregate(pipeline)
        rows = await cursor.to_list()
        return [{"name": r["_id"], "count": r["count"]} for r in rows if r.get("_id")]

    async def create(self, product_doc: dict[str, Any]) -> dict:
        result = await self.collection.insert_one(product_doc)
        created = await self.collection.find_one({"_id": result.inserted_id})
        return created if created is not None else {**product_doc, "_id": result.inserted_id}

    async def update(self, product_id: ObjectId, updates: dict[str, Any]) -> dict | None:
        return await self.collection.find_one_and_update(
            {"_id": product_id},
            {"$set": updates},
            return_document=ReturnDocument.AFTER,
        )

    async def delete(self, product_id: ObjectId) -> bool:
        result = await self.collection.delete_one({"_id": product_id})
        return result.deleted_count > 0

    async def decrement_stock(self, product_id: ObjectId, quantity: int) -> dict | None:
        return await self.collection.find_one_and_update(
            {"_id": product_id, "stock": {"$gte": quantity}},
            {"$inc": {"stock": -quantity}},
            return_document=ReturnDocument.AFTER,
        )
