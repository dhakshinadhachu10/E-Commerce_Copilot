from fastapi import APIRouter, Depends, Query

from app.controllers.product_controller import get_product_service
from app.core.dependencies import require_admin
from app.schemas.common import MessageResponse
from app.schemas.product import ProductCreate, ProductList, ProductOut, ProductUpdate
from app.services.product_service import ProductService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=ProductList, summary="List and search products")
async def list_products(
    q: str | None = Query(None, max_length=100),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=50),
    category: str | None = Query(None, max_length=80),
    brand: str | None = Query(None, max_length=80),
    min_price: float | None = Query(None, ge=0),
    max_price: float | None = Query(None, ge=0),
    sort_by: str = Query("title_asc", pattern="^(title_asc|price_asc|price_desc|rating_desc)$"),
    service: ProductService = Depends(get_product_service),
):
    if any(v is not None for v in (category, brand, min_price, max_price)) or sort_by != "title_asc":
        return await service.list_products(
            q,
            page,
            page_size,
            category=category,
            brand=brand,
            min_price=min_price,
            max_price=max_price,
            sort_by=sort_by,
        )
    return await service.list_products(q, page, page_size)


@router.get("/{product_id}", response_model=ProductOut, summary="Get one product")
async def get_product(product_id: str, service: ProductService = Depends(get_product_service)):
    return await service.get_product(product_id)


@router.post("", response_model=ProductOut, status_code=201, dependencies=[Depends(require_admin)], summary="Create product")
async def create_product(payload: ProductCreate, service: ProductService = Depends(get_product_service)):
    return await service.create_product(payload)


@router.patch("/{product_id}", response_model=ProductOut, dependencies=[Depends(require_admin)], summary="Update product")
async def update_product(
    product_id: str,
    payload: ProductUpdate,
    service: ProductService = Depends(get_product_service),
):
    return await service.update_product(product_id, payload)


@router.delete("/{product_id}", response_model=MessageResponse, dependencies=[Depends(require_admin)], summary="Delete product")
async def delete_product(product_id: str, service: ProductService = Depends(get_product_service)):
    await service.delete_product(product_id)
    return MessageResponse(message="Product deleted.")
