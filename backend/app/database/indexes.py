import logging

from pymongo import ASCENDING, DESCENDING, TEXT
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import PyMongoError

logger = logging.getLogger(__name__)


async def ensure_indexes(db: AsyncDatabase) -> None:
    """Create MongoDB indexes safely on startup."""
    try:
        await db["users"].create_index([("email", ASCENDING)], unique=True)
        await db["products"].create_index([("title", TEXT), ("description", TEXT), ("brand", TEXT), ("category", TEXT)])
        await db["products"].create_index([("category", ASCENDING), ("price", ASCENDING)])
        await db["carts"].create_index([("user_id", ASCENDING)], unique=True)
        await db["orders"].create_index([("user_id", ASCENDING), ("created_at", DESCENDING)])
        await db["reviews"].create_index([("product_id", ASCENDING), ("created_at", DESCENDING)])
        await db["conversations"].create_index([("user_id", ASCENDING), ("updated_at", DESCENDING)])
        await db["messages"].create_index([("conversation_id", ASCENDING), ("created_at", ASCENDING)])
        await db["knowledge_chunks"].create_index([("source_id", ASCENDING)])
    except PyMongoError as exc:
        logger.warning("Failed to ensure MongoDB indexes: %s", exc)
