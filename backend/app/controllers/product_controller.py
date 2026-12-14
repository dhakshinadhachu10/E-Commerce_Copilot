from fastapi import Depends

from app.database.mongodb import get_database
from app.repositories.product_repository import ProductRepository
from app.services.product_service import ProductService


def get_product_service(db=Depends(get_database)) -> ProductService:
    return ProductService(ProductRepository(db))
