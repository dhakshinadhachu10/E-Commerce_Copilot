from fastapi import Depends

from app.database.mongodb import get_database
from app.repositories.cart_repository import CartRepository
from app.repositories.chat_repository import ChatRepository
from app.repositories.knowledge_repository import KnowledgeRepository
from app.repositories.product_repository import ProductRepository
from app.services.chat_service import ChatService


def get_chat_service(db=Depends(get_database)) -> ChatService:
    return ChatService(
        chat_repo=ChatRepository(db),
        product_repo=ProductRepository(db),
        cart_repo=CartRepository(db),
        knowledge_repo=KnowledgeRepository(db),
    )
