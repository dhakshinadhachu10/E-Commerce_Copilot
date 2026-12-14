from fastapi import Depends

from app.database.mongodb import get_database
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def get_auth_service(db=Depends(get_database)) -> AuthService:
    return AuthService(UserRepository(db))
