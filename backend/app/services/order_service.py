from app.core.exceptions import AppError
from app.repositories.cart_repository import CartRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.order import OrderCreate, OrderItemOut, OrderList, OrderOut, ShippingAddress
from app.utils.object_id import to_object_id


def to_order_out(doc: dict) -> OrderOut:
    items = [
        OrderItemOut(
            product_id=i["product_id"],
            title=i["title"],
            brand=i.get("brand", ""),
            price=float(i["price"]),
            quantity=int(i["quantity"]),
            line_total=round(float(i["price"]) * int(i["quantity"]), 2),
        )
        for i in doc.get("items", [])
    ]
    return OrderOut(
        id=str(doc["_id"]),
        user_id=doc["user_id"],
        items=items,
        shipping_address=ShippingAddress(**doc["shipping_address"]),
        payment_method=doc.get("payment_method", "card"),
        payment_status=doc.get("payment_status", "pending"),
        payment_intent_id=doc.get("payment_intent_id"),
        subtotal=float(doc.get("subtotal", 0)),
        shipping_fee=float(doc.get("shipping_fee", 0)),
        tax=float(doc.get("tax", 0)),
        total=float(doc.get("total", 0)),
        status=doc.get("status", "pending"),
        created_at=doc["created_at"],
    )


class OrderService:
    def __init__(
        self,
        order_repo: OrderRepository,
        cart_repo: CartRepository,
        product_repo: ProductRepository,
    ) -> None:
        self.order_repo = order_repo
        self.cart_repo = cart_repo
        self.product_repo = product_repo

    async def create_order(self, user_id: str, payload: OrderCreate) -> OrderOut:
        cart = await self.cart_repo.get_by_user_id(user_id)
        raw_items = cart.get("items", []) if cart else []
        if not raw_items:
            raise AppError("EMPTY_CART", "Your cart is empty.", status_code=400)

        order_items: list[dict] = []
        subtotal = 0.0

        for entry in raw_items:
            oid = to_object_id(entry["product_id"])
            prod = await self.product_repo.get_by_id(oid)
            if prod is None:
                raise AppError("PRODUCT_NOT_FOUND", "One of the items in your cart no longer exists.", status_code=404)
            qty = int(entry["quantity"])
            if int(prod.get("stock", 0)) < qty:
                raise AppError("OUT_OF_STOCK", f"Insufficient stock for {prod.get('title')}.", status_code=400)
            price = float(prod.get("price", 0))
            subtotal += price * qty
            order_items.append(
                {
                    "product_id": str(prod["_id"]),
                    "title": prod.get("title", ""),
                    "brand": prod.get("brand", ""),
                    "price": price,
                    "quantity": qty,
                }
            )

        for item in order_items:
            decremented = await self.product_repo.decrement_stock(to_object_id(item["product_id"]), item["quantity"])
            if decremented is None:
                raise AppError("OUT_OF_STOCK", f"Insufficient stock for {item['title']}.", status_code=400)

        subtotal = round(subtotal, 2)
        shipping_fee = 0.0 if subtotal >= 999 else 79.0
        tax = round(subtotal * 0.18, 2)
        total = round(subtotal + shipping_fee + tax, 2)

        payment_status = "pending" if payload.payment_method == "cod" else "paid"
        order_status = "confirmed" if payment_status == "paid" else "pending"

        doc = await self.order_repo.create(
            {
                "user_id": user_id,
                "items": order_items,
                "shipping_address": payload.shipping_address.model_dump(),
                "payment_method": payload.payment_method,
                "payment_status": payment_status,
                "payment_intent_id": payload.payment_intent_id,
                "subtotal": subtotal,
                "shipping_fee": shipping_fee,
                "tax": tax,
                "total": total,
                "status": order_status,
            }
        )
        await self.cart_repo.clear(user_id)
        return to_order_out(doc)

    async def list_user_orders(self, user_id: str, skip: int = 0, limit: int = 20) -> OrderList:
        docs, total = await self.order_repo.list_by_user(user_id, skip=skip, limit=limit)
        return OrderList(items=[to_order_out(d) for d in docs], total=total)

    async def get_order(self, order_id: str, user_id: str, is_admin: bool = False) -> OrderOut:
        oid = to_object_id(order_id, error_code="ORDER_NOT_FOUND", message="Order not found.")
        doc = await self.order_repo.find_by_id(oid)
        if doc is None:
            raise AppError("ORDER_NOT_FOUND", "Order not found.", status_code=404)
        if not is_admin and doc.get("user_id") != user_id:
            raise AppError("FORBIDDEN", "You do not have access to this order.", status_code=403)
        return to_order_out(doc)

    async def list_all_orders(self, skip: int = 0, limit: int = 50) -> OrderList:
        docs, total = await self.order_repo.list_all(skip=skip, limit=limit)
        return OrderList(items=[to_order_out(d) for d in docs], total=total)

    async def update_status(self, order_id: str, status: str) -> OrderOut:
        oid = to_object_id(order_id, error_code="ORDER_NOT_FOUND", message="Order not found.")
        updated = await self.order_repo.update_status(oid, status)
        if updated is None:
            raise AppError("ORDER_NOT_FOUND", "Order not found.", status_code=404)
        return to_order_out(updated)
