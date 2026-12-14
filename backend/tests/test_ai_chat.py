from datetime import datetime, timezone

from bson import ObjectId
from fastapi.testclient import TestClient

from app.ai.nlp.query_parser import parse_shopping_query
from app.ai.transformers.sentiment import analyze_sentiment
from app.controllers.chat_controller import get_chat_service
from app.core.dependencies import get_optional_user
from app.main import app
from app.services.chat_service import ChatService

SHOE_ID = ObjectId()


class FakeProductRepo:
    async def list_all(self, limit: int = 200):
        return [
            {
                "_id": SHOE_ID,
                "title": "TrailRun Waterproof Shoe",
                "description": "Grippy waterproof trail running shoe.",
                "brand": "Stride",
                "category": "Shoes",
                "price": 2799.0,
                "stock": 10,
                "rating": 4.8,
                "tags": ["waterproof", "trail"],
            }
        ]


class FakeChatRepo:
    def __init__(self):
        self.conversations = {}
        self.messages = []

    async def create_conversation(self, user_id, title="Shopping Chat"):
        oid = ObjectId()
        now = datetime.now(timezone.utc)
        doc = {"_id": oid, "user_id": user_id, "title": title, "created_at": now, "updated_at": now}
        self.conversations[oid] = doc
        return doc

    async def get_conversation(self, oid):
        return self.conversations.get(oid)

    async def touch_conversation(self, oid, title=None):
        return None

    async def list_messages(self, conversation_id: str, limit: int = 50):
        return [m for m in self.messages if m["conversation_id"] == conversation_id]

    async def add_message(self, doc: dict):
        saved = {**doc, "_id": ObjectId(), "created_at": datetime.now(timezone.utc)}
        self.messages.append(saved)
        return saved


class FakeCartRepo:
    async def get_by_user_id(self, user_id: str):
        return None


def test_nlp_query_parser_and_sentiment():
    parsed = parse_shopping_query("find waterproof trail shoes under 3000")
    assert parsed.intent == "search_product"
    assert parsed.entities["category"] == "Shoes"
    assert parsed.entities["max_price"] == 3000.0

    pos = analyze_sentiment("Amazing waterproof grip and very comfortable!", rating=5)
    assert pos.label == "positive"
    assert pos.score > 0


def test_chat_copilot_endpoint():
    chat_repo = FakeChatRepo()
    app.dependency_overrides[get_optional_user] = lambda: None
    app.dependency_overrides[get_chat_service] = lambda: ChatService(
        chat_repo=chat_repo,
        product_repo=FakeProductRepo(),
        cart_repo=FakeCartRepo(),
        knowledge_repo=None,
    )
    client = TestClient(app)

    res = client.post("/api/v1/chat/message", json={"message": "find waterproof shoes under 3000"})
    assert res.status_code == 200
    body = res.json()
    assert body["assistant_message"]["intent"] == "search_product"
    assert len(body["assistant_message"]["products"]) == 1
    assert body["assistant_message"]["products"][0]["title"] == "TrailRun Waterproof Shoe"
    app.dependency_overrides.clear()
