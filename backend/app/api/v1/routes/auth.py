from fastapi import APIRouter, Depends

from app.controllers.auth_controller import get_auth_service
from app.core.dependencies import get_current_user
from app.core.rate_limit import rate_limit_dependency
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserOut
from app.services.auth_service import AuthService, to_user_out

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201,
    dependencies=[Depends(rate_limit_dependency)],
    summary="Register a new customer account",
)
async def register(payload: RegisterRequest, service: AuthService = Depends(get_auth_service)):
    return await service.register(payload)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit_dependency)],
    summary="Authenticate and receive JWT tokens",
)
async def login(payload: LoginRequest, service: AuthService = Depends(get_auth_service)):
    return await service.login(payload)


@router.post("/refresh", response_model=TokenResponse, summary="Refresh access token")
async def refresh(payload: RefreshRequest, service: AuthService = Depends(get_auth_service)):
    return await service.refresh(payload.refresh_token)


@router.get("/me", response_model=UserOut, summary="Get current authenticated user")
async def me(current_user: dict = Depends(get_current_user)):
    return to_user_out(current_user)
