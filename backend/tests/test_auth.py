from bson import ObjectId
from fastapi.testclient import TestClient

from app.controllers.auth_controller import get_auth_service
from app.core.security import create_access_token, hash_password
from app.main import app
from app.services.auth_service import AuthService


class FakeUserRepo:
    def __init__(self):
        self.users = []

    async def get_by_email(self, email: str):
        e = email.strip().lower()
        return next((u for u in self.users if u["email"] == e), None)

    async def get_by_id(self, user_id: ObjectId):
        return next((u for u in self.users if u["_id"] == user_id), None)

    async def create(self, doc: dict):
        saved = {
            **doc,
            "_id": ObjectId(),
            "wishlist": [],
            "preferences": {},
            "is_active": True,
        }
        self.users.append(saved)
        return saved


def test_register_login_and_refresh():
    repo = FakeUserRepo()
    app.dependency_overrides[get_auth_service] = lambda: AuthService(repo)
    client = TestClient(app)

    reg = client.post(
        "/api/v1/auth/register",
        json={"name": "Alice", "email": "alice@example.com", "password": "secret123"},
    )
    assert reg.status_code == 201
    tokens = reg.json()
    assert tokens["user"]["email"] == "alice@example.com"
    assert tokens["access_token"]

    dup = client.post(
        "/api/v1/auth/register",
        json={"name": "Alice", "email": "alice@example.com", "password": "secret123"},
    )
    assert dup.status_code == 409

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "secret123"},
    )
    assert login.status_code == 200
    assert login.json()["access_token"]

    refreshed = client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert refreshed.status_code == 200
    assert refreshed.json()["access_token"]

    bad_login = client.post(
        "/api/v1/auth/login",
        json={"email": "alice@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401
    app.dependency_overrides.clear()


def test_jwt_token_roundtrip():
    uid = str(ObjectId())
    token = create_access_token(uid, role="admin")
    assert len(token.split(".")) == 3
    hashed = hash_password("pass1234")
    assert hashed.startswith("pbkdf2_sha256$")
