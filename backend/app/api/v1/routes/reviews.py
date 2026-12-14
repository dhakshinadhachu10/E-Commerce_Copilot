from fastapi import APIRouter, Depends

from app.controllers.review_controller import get_review_service
from app.core.dependencies import get_current_user
from app.schemas.common import MessageResponse
from app.schemas.review import ReviewCreate, ReviewListOut, ReviewOut
from app.services.review_service import ReviewService

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("/product/{product_id}", response_model=ReviewListOut, summary="List product reviews and summary")
async def list_reviews(product_id: str, service: ReviewService = Depends(get_review_service)):
    return await service.list_product_reviews(product_id)


@router.post("/product/{product_id}", response_model=ReviewOut, status_code=201, summary="Add a product review")
async def create_review(
    product_id: str,
    payload: ReviewCreate,
    current_user: dict = Depends(get_current_user),
    service: ReviewService = Depends(get_review_service),
):
    return await service.create_review(product_id, current_user, payload)


@router.delete("/{review_id}", response_model=MessageResponse, summary="Delete a review")
async def delete_review(
    review_id: str,
    current_user: dict = Depends(get_current_user),
    service: ReviewService = Depends(get_review_service),
):
    await service.delete_review(review_id, current_user)
    return MessageResponse(message="Review deleted.")
