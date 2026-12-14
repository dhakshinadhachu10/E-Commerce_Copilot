from fastapi import APIRouter, Depends

from app.controllers.auth_controller import get_auth_service
from app.core.dependencies import get_current_user
from app.schemas.user import UserOut, UserUpdate
from app.services.auth_service import AuthService, to_user_out

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/profile", response_model=UserOut, summary="Get current user profile")
async def get_profile(current_user: dict = Depends(get_current_user)):
    return to_user_out(current_user)


@router.patch("/profile", response_model=UserOut, summary="Update user profile or preferences")
async def update_profile(
    payload: UserUpdate,
    current_user: dict = Depends(get_current_user),
    service: AuthService = Depends(get_auth_service),
):
    return await service.update_profile(current_user, payload)
