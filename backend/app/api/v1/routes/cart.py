from fastapi import APIRouter, Depends

from app.controllers.cart_controller import get_cart_service
from app.core.dependencies import get_current_user
from app.schemas.cart import CartItemIn, CartItemUpdate, CartOut
from app.services.cart_service import CartService

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.get("", response_model=CartOut, summary="Get current user cart")
async def get_cart(
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.get_cart(str(current_user["_id"]))


@router.post("/items", response_model=CartOut, summary="Add item to cart")
async def add_to_cart(
    payload: CartItemIn,
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.add_item(str(current_user["_id"]), payload.product_id, payload.quantity)


@router.patch("/items/{product_id}", response_model=CartOut, summary="Update cart item quantity")
async def update_cart_item(
    product_id: str,
    payload: CartItemUpdate,
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.update_item(str(current_user["_id"]), product_id, payload.quantity)


@router.delete("/items/{product_id}", response_model=CartOut, summary="Remove item from cart")
async def remove_cart_item(
    product_id: str,
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.remove_item(str(current_user["_id"]), product_id)


@router.delete("", response_model=CartOut, summary="Clear cart")
async def clear_cart(
    current_user: dict = Depends(get_current_user),
    service: CartService = Depends(get_cart_service),
):
    return await service.clear_cart(str(current_user["_id"]))
