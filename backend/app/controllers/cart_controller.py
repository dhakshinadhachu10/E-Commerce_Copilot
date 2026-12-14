from fastapi import Depends

from app.database.mongodb import get_database
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository
from app.services.cart_service import CartService


def get_cart_service(db=Depends(get_database)) -> CartService:
    return CartService(CartRepository(db), ProductRepository(db))
