from fastapi import APIRouter, Depends

from app.controllers.product_controller import get_product_service
from app.schemas.product import CategoryOut
from app.services.product_service import ProductService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=list[CategoryOut], summary="List product categories with counts")
async def list_categories(service: ProductService = Depends(get_product_service)):
    return await service.list_categories()
