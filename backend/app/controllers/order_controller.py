from fastapi import Depends

from app.database.mongodb import get_database
from app.repositories.cart_repository import CartRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.services.order_service import OrderService


def get_order_service(db=Depends(get_database)) -> OrderService:
    return OrderService(OrderRepository(db), CartRepository(db), ProductRepository(db))
