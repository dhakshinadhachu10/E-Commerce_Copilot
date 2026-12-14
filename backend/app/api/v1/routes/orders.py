from fastapi import APIRouter, Depends, Query

from app.controllers.order_controller import get_order_service
from app.core.dependencies import get_current_user
from app.schemas.order import OrderCreate, OrderList, OrderOut
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["Orders"])


@router.post("", response_model=OrderOut, status_code=201, summary="Place order from cart")
async def create_order(
    payload: OrderCreate,
    current_user: dict = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    return await service.create_order(str(current_user["_id"]), payload)


@router.get("", response_model=OrderList, summary="List current user's orders")
async def list_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=50),
    current_user: dict = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    return await service.list_user_orders(str(current_user["_id"]), skip=skip, limit=limit)


@router.get("/{order_id}", response_model=OrderOut, summary="Get order details")
async def get_order(
    order_id: str,
    current_user: dict = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    return await service.get_order(
        order_id,
        user_id=str(current_user["_id"]),
        is_admin=current_user.get("role") == "admin",
    )
