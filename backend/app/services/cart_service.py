from bson import ObjectId

from app.core.exceptions import AppError
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.cart import CartItemOut, CartOut
from app.utils.object_id import to_object_id


class CartService:
    def __init__(self, cart_repo: CartRepository, product_repo: ProductRepository) -> None:
        self.cart_repo = cart_repo
        self.product_repo = product_repo

    async def get_cart(self, user_id: str) -> CartOut:
        cart = await self.cart_repo.get_by_user_id(user_id)
        raw_items = cart.get("items", []) if cart else []
        return await self._hydrate_cart(raw_items)

    async def add_item(self, user_id: str, product_id: str, quantity: int) -> CartOut:
        oid = to_object_id(product_id)
        product = await self.product_repo.get_by_id(oid)
        if product is None:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)

        cart = await self.cart_repo.get_by_user_id(user_id)
        items = list(cart.get("items", [])) if cart else []

        found = False
        for item in items:
            if item["product_id"] == product_id:
                new_qty = item["quantity"] + quantity
                if new_qty > int(product.get("stock", 0)):
                    raise AppError("OUT_OF_STOCK", f"Only {product.get('stock', 0)} left in stock.", status_code=400)
                item["quantity"] = new_qty
                found = True
                break

        if not found:
            if quantity > int(product.get("stock", 0)):
                raise AppError("OUT_OF_STOCK", f"Only {product.get('stock', 0)} left in stock.", status_code=400)
            items.append({"product_id": product_id, "quantity": quantity})

        await self.cart_repo.save_items(user_id, items)
        return await self._hydrate_cart(items)

    async def update_item(self, user_id: str, product_id: str, quantity: int) -> CartOut:
        oid = to_object_id(product_id)
        if quantity > 0:
            product = await self.product_repo.get_by_id(oid)
            if product is None:
                raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)
            if quantity > int(product.get("stock", 0)):
                raise AppError("OUT_OF_STOCK", f"Only {product.get('stock', 0)} left in stock.", status_code=400)

        cart = await self.cart_repo.get_by_user_id(user_id)
        items = list(cart.get("items", [])) if cart else []

        if quantity <= 0:
            items = [i for i in items if i["product_id"] != product_id]
        else:
            updated = False
            for item in items:
                if item["product_id"] == product_id:
                    item["quantity"] = quantity
                    updated = True
                    break
            if not updated:
                items.append({"product_id": product_id, "quantity": quantity})

        await self.cart_repo.save_items(user_id, items)
        return await self._hydrate_cart(items)

    async def remove_item(self, user_id: str, product_id: str) -> CartOut:
        return await self.update_item(user_id, product_id, 0)

    async def clear_cart(self, user_id: str) -> CartOut:
        await self.cart_repo.clear(user_id)
        return CartOut(items=[], item_count=0, subtotal=0.0)

    async def _hydrate_cart(self, raw_items: list[dict]) -> CartOut:
        if not raw_items:
            return CartOut(items=[], item_count=0, subtotal=0.0)

        oids = [ObjectId(i["product_id"]) for i in raw_items if ObjectId.is_valid(i["product_id"])]
        products = await self.product_repo.get_many_by_ids(oids)
        by_id = {str(p["_id"]): p for p in products}

        items_out: list[CartItemOut] = []
        subtotal = 0.0
        item_count = 0
        for entry in raw_items:
            prod = by_id.get(entry["product_id"])
            if prod is None:
                continue
            qty = int(entry["quantity"])
            price = float(prod.get("price", 0))
            line_total = round(price * qty, 2)
            subtotal += line_total
            item_count += qty
            items_out.append(
                CartItemOut(
                    product_id=str(prod["_id"]),
                    title=prod.get("title", ""),
                    brand=prod.get("brand", ""),
                    category=prod.get("category", ""),
                    price=price,
                    stock=int(prod.get("stock", 0)),
                    image_url=prod.get("image_url", ""),
                    quantity=qty,
                    line_total=line_total,
                )
            )
        return CartOut(items=items_out, item_count=item_count, subtotal=round(subtotal, 2))
