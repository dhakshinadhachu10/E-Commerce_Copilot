from fastapi import APIRouter, Depends, Query

from app.controllers.order_controller import get_order_service
from app.core.dependencies import require_admin
from app.database.mongodb import get_database
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.user_repository import UserRepository
from app.schemas.order import OrderList, OrderOut, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(require_admin)])


@router.get("/stats", summary="Admin dashboard summary metrics")
async def dashboard_stats(db=Depends(get_database)):
    product_count = await ProductRepository(db).collection.count_documents({})
    user_count = await UserRepository(db).count({})
    order_repo = OrderRepository(db)
    orders, total_orders = await order_repo.list_all(limit=500)
    total_revenue = round(sum(float(o.get("total", 0)) for o in orders if o.get("status") != "cancelled"), 2)
    pending_orders = sum(1 for o in orders if o.get("status") in ("pending", "confirmed", "packed"))
    return {
        "total_products": product_count,
        "total_users": user_count,
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "total_revenue": total_revenue,
    }


@router.get("/orders", response_model=OrderList, summary="List all orders for admin")
async def list_all_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    service: OrderService = Depends(get_order_service),
):
    return await service.list_all_orders(skip=skip, limit=limit)


@router.patch("/orders/{order_id}", response_model=OrderOut, summary="Update order status")
async def update_order_status(
    order_id: str,
    payload: OrderStatusUpdate,
    service: OrderService = Depends(get_order_service),
):
    return await service.update_status(order_id, payload.status)
