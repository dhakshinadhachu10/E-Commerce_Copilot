from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.exceptions import register_exception_handlers
from app.core.logging import setup_logging
from app.database.indexes import ensure_indexes
from app.database.mongodb import close_mongo_connection, connect_to_mongo, get_database, ping_mongo


@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_mongo()
    if await ping_mongo():
        await ensure_indexes(get_database())
    yield
    await close_mongo_connection()


def create_app() -> FastAPI:
    setup_logging()
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    register_exception_handlers(app)
    app.include_router(api_router)
    return app


app = create_app()
