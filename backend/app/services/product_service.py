from app.ai.embeddings.embedder import embed_text
from app.ai.vector_store.mongo_vector_store import product_to_text
from app.core.exceptions import AppError
from app.repositories.product_repository import ProductRepository
from app.schemas.product import CategoryOut, ProductCreate, ProductList, ProductOut, ProductUpdate
from app.utils.object_id import to_object_id


def to_product_out(doc: dict) -> ProductOut:
    return ProductOut(
        id=str(doc["_id"]),
        title=doc.get("title", ""),
        description=doc.get("description", ""),
        brand=doc.get("brand", ""),
        category=doc.get("category", ""),
        price=float(doc.get("price", 0)),
        stock=int(doc.get("stock", 0)),
        image_url=doc.get("image_url", ""),
        tags=doc.get("tags", []),
        specs=doc.get("specs", {}),
        rating=float(doc.get("rating", 0.0)),
        review_count=int(doc.get("review_count", 0)),
    )


class ProductService:
    def __init__(self, repository: ProductRepository):
        self.repository = repository

    async def list_products(
        self,
        q: str | None,
        page: int,
        page_size: int,
        category: str | None = None,
        brand: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        sort_by: str = "title_asc",
    ) -> ProductList:
        skip = (page - 1) * page_size
        if any(v is not None for v in (category, brand, min_price, max_price)) or sort_by != "title_asc":
            docs, total = await self.repository.search_filtered(
                q=q,
                category=category,
                brand=brand,
                min_price=min_price,
                max_price=max_price,
                sort_by=sort_by,
                skip=skip,
                limit=page_size,
            )
        else:
            docs, total = await self.repository.search(q, skip, page_size)
        return ProductList(
            items=[to_product_out(d) for d in docs], total=total, page=page, page_size=page_size
        )

    async def get_product(self, product_id: str) -> ProductOut:
        doc = await self.repository.get_by_id(to_object_id(product_id))
        if doc is None:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)
        return to_product_out(doc)

    async def create_product(self, payload: ProductCreate) -> ProductOut:
        doc = payload.model_dump()
        doc["rating"] = 0.0
        doc["review_count"] = 0
        doc["embedding"] = embed_text(product_to_text(doc))
        created = await self.repository.create(doc)
        return to_product_out(created)

    async def update_product(self, product_id: str, payload: ProductUpdate) -> ProductOut:
        oid = to_object_id(product_id)
        existing = await self.repository.get_by_id(oid)
        if existing is None:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)
        updates = payload.model_dump(exclude_none=True)
        if not updates:
            return to_product_out(existing)
        merged = {**existing, **updates}
        updates["embedding"] = embed_text(product_to_text(merged))
        updated = await self.repository.update(oid, updates)
        if updated is None:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)
        return to_product_out(updated)

    async def delete_product(self, product_id: str) -> None:
        deleted = await self.repository.delete(to_object_id(product_id))
        if not deleted:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)

    async def list_categories(self) -> list[CategoryOut]:
        rows = await self.repository.list_categories()
        return [CategoryOut(**row) for row in rows]
