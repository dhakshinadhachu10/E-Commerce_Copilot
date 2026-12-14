from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.exceptions import AppError
from app.core.security import decode_token
from app.database.mongodb import get_database
from app.repositories.user_repository import UserRepository
from app.utils.object_id import to_object_id

bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db=Depends(get_database),
) -> dict:
    """Resolve and return the authenticated user document from a Bearer JWT."""
    if credentials is None or not credentials.credentials:
        raise AppError("UNAUTHORIZED", "Authentication credentials were not provided.", status_code=401)

    payload = decode_token(credentials.credentials, expected_type="access")
    user_id = payload.get("sub")
    if not user_id:
        raise AppError("INVALID_TOKEN", "Token subject missing.", status_code=401)

    repo = UserRepository(db)
    user = await repo.get_by_id(to_object_id(user_id, error_code="UNAUTHORIZED", message="User not found."))
    if user is None:
        raise AppError("UNAUTHORIZED", "User account no longer exists.", status_code=401)
    if not user.get("is_active", True):
        raise AppError("FORBIDDEN", "User account is inactive.", status_code=403)
    return user


async def get_optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db=Depends(get_database),
) -> dict | None:
    """Return the authenticated user when a valid Bearer token is present, otherwise None."""
    if credentials is None or not credentials.credentials:
        return None
    try:
        return await get_current_user(credentials, db)
    except AppError:
        return None


async def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Ensure the authenticated user has the admin role."""
    if current_user.get("role") != "admin":
        raise AppError("FORBIDDEN", "Administrator privileges required.", status_code=403)
    return current_user
