from pymongo.errors import DuplicateKeyError

from app.core.exceptions import AppError
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserSummary
from app.schemas.user import UserOut, UserUpdate
from app.utils.object_id import to_object_id


def to_user_out(doc: dict) -> UserOut:
    return UserOut(
        id=str(doc["_id"]),
        name=doc.get("name", ""),
        email=doc.get("email", ""),
        role=doc.get("role", "customer"),
        is_active=doc.get("is_active", True),
        wishlist=doc.get("wishlist", []),
        preferences=doc.get("preferences", {}),
    )


def _issue_tokens(user_doc: dict) -> TokenResponse:
    user_id = str(user_doc["_id"])
    role = user_doc.get("role", "customer")
    return TokenResponse(
        access_token=create_access_token(user_id, role=role),
        refresh_token=create_refresh_token(user_id, role=role),
        user=UserSummary(
            id=user_id,
            name=user_doc.get("name", ""),
            email=user_doc.get("email", ""),
            role=role,
        ),
    )


class AuthService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def register(self, payload: RegisterRequest) -> TokenResponse:
        existing = await self.user_repo.get_by_email(payload.email)
        if existing is not None:
            raise AppError("EMAIL_EXISTS", "An account with this email already exists.", status_code=409)
        try:
            user = await self.user_repo.create(
                {
                    "name": payload.name.strip(),
                    "email": payload.email.strip().lower(),
                    "password_hash": hash_password(payload.password),
                    "role": "customer",
                }
            )
        except DuplicateKeyError as exc:
            raise AppError("EMAIL_EXISTS", "An account with this email already exists.", status_code=409) from exc
        return _issue_tokens(user)

    async def login(self, payload: LoginRequest) -> TokenResponse:
        user = await self.user_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.get("password_hash", "")):
            raise AppError("INVALID_CREDENTIALS", "Invalid email or password.", status_code=401)
        if not user.get("is_active", True):
            raise AppError("FORBIDDEN", "Account is disabled.", status_code=403)
        return _issue_tokens(user)

    async def refresh(self, refresh_token: str) -> TokenResponse:
        payload = decode_token(refresh_token, expected_type="refresh")
        user_id = payload.get("sub")
        if not user_id:
            raise AppError("INVALID_TOKEN", "Invalid refresh token.", status_code=401)
        user = await self.user_repo.get_by_id(
            to_object_id(user_id, error_code="UNAUTHORIZED", message="User not found.", status_code=401)
        )
        if user is None:
            raise AppError("UNAUTHORIZED", "User not found.", status_code=401)
        return _issue_tokens(user)

    async def update_profile(self, user_doc: dict, payload: UserUpdate) -> UserOut:
        updates = payload.model_dump(exclude_none=True)
        if not updates:
            return to_user_out(user_doc)
        updated = await self.user_repo.update_profile(user_doc["_id"], updates)
        if updated is None:
            raise AppError("USER_NOT_FOUND", "User not found.", status_code=404)
        return to_user_out(updated)
