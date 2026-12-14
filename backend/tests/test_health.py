from fastapi.testclient import TestClient

from app.api.v1.routes import health
from app.main import app

client = TestClient(app)


def test_health_ok(monkeypatch):
    async def fake_ping():
        return True

    monkeypatch.setattr(health, "ping_mongo", fake_ping)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"


def test_health_database_down(monkeypatch):
    async def fake_ping():
        return False

    monkeypatch.setattr(health, "ping_mongo", fake_ping)
    response = client.get("/api/v1/health")
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "DATABASE_UNAVAILABLE"


def test_unknown_route_uses_error_shape():
    response = client.get("/api/v1/nothing")
    assert response.status_code == 404
    assert response.json()["error"]["code"] == "HTTP_ERROR"
