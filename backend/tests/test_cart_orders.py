from bson import ObjectId
from fastapi.testclient import TestClient

from app.controllers.cart_controller import get_cart_service
from app.controllers.order_controller import get_order_service
from app.core.dependencies import get_current_user
from app.main import app
from app.services.cart_service import CartService
from app.services.order_service import OrderService

PRODUCT_ID = ObjectId()
USER_ID = ObjectId()


class FakeProductRepo:
    def __init__(self):
        self.products = {
            PRODUCT_ID: {
                "_id": PRODUCT_ID,
                "title": "TrailRun Waterproof Shoe",
                "description": "Grippy shoe",
                "brand": "Stride",
                "category": "Shoes",
                "price": 2799.0,
                "stock": 5,
            }
        }

    async def get_by_id(self, oid: ObjectId):
        return self.products.get(oid)

    async def get_many_by_ids(self, oids: list[ObjectId]):
        return [self.products[o] for o in oids if o in self.products]

    async def decrement_stock(self, oid: ObjectId, qty: int):
        prod = self.products.get(oid)
        if prod and prod["stock"] >= qty:
            prod["stock"] -= qty
            return prod
        return None


class FakeCartRepo:
    def __init__(self):
        self.carts = {}

    async def get_by_user_id(self, user_id: str):
        return self.carts.get(user_id)

    async def save_items(self, user_id: str, items: list[dict]):
        self.carts[user_id] = {"user_id": user_id, "items": items}
        return self.carts[user_id]

    async def clear(self, user_id: str):
        self.carts[user_id] = {"user_id": user_id, "items": []}


class FakeOrderRepo:
    def __init__(self):
        self.orders = []

    async def create(self, doc: dict):
        from datetime import datetime, timezone

        saved = {**doc, "_id": ObjectId(), "created_at": datetime.now(timezone.utc)}
        self.orders.append(saved)
        return saved

    async def list_by_user(self, user_id: str, skip: int = 0, limit: int = 20):
        matched = [o for o in self.orders if o["user_id"] == user_id]
        return matched[skip : skip + limit], len(matched)


def test_cart_and_checkout_flow():
    prod_repo = FakeProductRepo()
    cart_repo = FakeCartRepo()
    order_repo = FakeOrderRepo()

    app.dependency_overrides[get_current_user] = lambda: {"_id": USER_ID, "name": "Demo", "role": "customer"}
    app.dependency_overrides[get_cart_service] = lambda: CartService(cart_repo, prod_repo)
    app.dependency_overrides[get_order_service] = lambda: OrderService(order_repo, cart_repo, prod_repo)

    client = TestClient(app)

    res = client.post("/api/v1/cart/items", json={"product_id": str(PRODUCT_ID), "quantity": 2})
    assert res.status_code == 200
    assert res.json()["item_count"] == 2
    assert res.json()["subtotal"] == 5598.0

    order_res = client.post(
        "/api/v1/orders",
        json={
            "shipping_address": {
                "full_name": "Demo Shopper",
                "phone": "9876543210",
                "line1": "123 MG Road",
                "city": "Bengaluru",
                "state": "Karnataka",
                "postal_code": "560001",
                "country": "India",
            },
            "payment_method": "card",
        },
    )
    assert order_res.status_code == 201
    order_data = order_res.json()
    assert order_data["shipping_fee"] == 0.0
    assert order_data["status"] == "confirmed"
    assert prod_repo.products[PRODUCT_ID]["stock"] == 3

    orders_list = client.get("/api/v1/orders")
    assert orders_list.status_code == 200
    assert orders_list.json()["total"] == 1
    app.dependency_overrides.clear()
