from fastapi import APIRouter

from app.core.config import get_settings
from app.core.exceptions import AppError
from app.database.mongodb import ping_mongo
from app.schemas.common import HealthResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthResponse, summary="Check API and database")
async def health_check() -> HealthResponse:
    if not await ping_mongo():
        raise AppError("DATABASE_UNAVAILABLE", "Cannot reach MongoDB.", status_code=503)
    return HealthResponse(status="ok", database="connected", environment=get_settings().app_env)
