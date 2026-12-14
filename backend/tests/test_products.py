from bson import ObjectId
from fastapi.testclient import TestClient

from app.controllers.product_controller import get_product_service
from app.main import app
from app.services.product_service import ProductService

DOC = {"_id": ObjectId(), "title": "Shoe", "description": "d", "brand": "b",
       "category": "Shoes", "price": 100, "stock": 1}


class FakeRepository:
    async def search(self, q, skip, limit):
        return [DOC], 1

    async def get_by_id(self, product_id):
        return DOC if product_id == DOC["_id"] else None


def test_products():
    app.dependency_overrides[get_product_service] = lambda: ProductService(FakeRepository())
    client = TestClient(app)
    assert client.get("/api/v1/products").json()["total"] == 1
    assert client.get(f"/api/v1/products/{DOC['_id']}").json()["title"] == "Shoe"
    assert client.get("/api/v1/products/bad-id").status_code == 404
    assert client.get("/api/v1/products?page=0").status_code == 422
    app.dependency_overrides.clear()
