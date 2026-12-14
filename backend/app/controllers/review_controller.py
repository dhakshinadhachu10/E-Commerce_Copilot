from fastapi import Depends

from app.database.mongodb import get_database
from app.repositories.product_repository import ProductRepository
from app.repositories.review_repository import ReviewRepository
from app.services.review_service import ReviewService


def get_review_service(db=Depends(get_database)) -> ReviewService:
    return ReviewService(ReviewRepository(db), ProductRepository(db))
