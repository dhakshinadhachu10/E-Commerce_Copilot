import logging

from pymongo import AsyncMongoClient
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import PyMongoError

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class MongoDB:
    client: AsyncMongoClient | None = None
    db: AsyncDatabase | None = None


mongodb = MongoDB()


async def connect_to_mongo() -> None:
    settings = get_settings()
    mongodb.client = AsyncMongoClient(
        settings.mongodb_uri,
        serverSelectionTimeoutMS=5000,
    )
    mongodb.db = mongodb.client[settings.mongodb_db]
    if await ping_mongo():
        logger.info("Connected to MongoDB database '%s'", settings.mongodb_db)
    else:
        logger.warning("MongoDB is not reachable. Check MONGODB_URI and the server.")


async def ping_mongo() -> bool:
    if mongodb.client is None:
        return False
    try:
        await mongodb.client.admin.command("ping")
        return True
    except PyMongoError as error:
        logger.error("MongoDB ping failed: %s", type(error).__name__)
        return False


async def close_mongo_connection() -> None:
    if mongodb.client is not None:
        await mongodb.client.close()
        mongodb.client = None
        mongodb.db = None


def get_database() -> AsyncDatabase:
    if mongodb.db is None:
        raise RuntimeError("Database is not initialised")
    return mongodb.db
