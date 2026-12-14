from typing import Any

from app.ai.nlp.query_parser import ParsedQuery
from app.ai.recommendation.recommender import HybridRecommender
from app.ai.vector_store.mongo_vector_store import MongoVectorStore
from app.repositories.cart_repository import CartRepository
from app.repositories.product_repository import ProductRepository


class ShoppingTools:
    """Domain tools available to the Shopping Copilot agent."""

    def __init__(
        self,
        product_repo: ProductRepository,
        cart_repo: CartRepository | None = None,
    ) -> None:
        self.product_repo = product_repo
        self.cart_repo = cart_repo
        self.vector_store = MongoVectorStore()
        self.recommender = HybridRecommender()

    async def search_catalog(self, parsed: ParsedQuery, limit: int = 4) -> list[dict[str, Any]]:
        entities = parsed.entities
        all_products = await self.product_repo.list_all(limit=200)
        filtered = all_products

        if entities.get("category"):
            cat = entities["category"].lower()
            cat_matches = [p for p in filtered if (p.get("category") or "").lower() == cat]
            if cat_matches:
                filtered = cat_matches

        if entities.get("brand"):
            brand = entities["brand"].lower()
            brand_matches = [p for p in filtered if (p.get("brand") or "").lower() == brand]
            if brand_matches:
                filtered = brand_matches

        if entities.get("max_price") is not None:
            max_p = float(entities["max_price"])
            filtered = [p for p in filtered if float(p.get("price", 0)) <= max_p]

        if entities.get("min_price") is not None:
            min_p = float(entities["min_price"])
            filtered = [p for p in filtered if float(p.get("price", 0)) >= min_p]

        if not filtered:
            return []

        query_for_rank = parsed.search_terms or parsed.raw_query
        ranked = self.vector_store.score_documents(query_for_rank, filtered)
        positive = [doc for doc, score in ranked if score > 0.05]
        if positive:
            return positive[:limit]
        return self.recommender.recommend_popular(filtered, limit=limit)

    async def get_cart_summary(self, user_id: str | None) -> dict[str, Any] | None:
        if not user_id or self.cart_repo is None:
            return None
        cart = await self.cart_repo.get_by_user_id(user_id)
        if not cart or not cart.get("items"):
            return {"item_count": 0, "subtotal": 0.0}

        all_products = await self.product_repo.list_all(limit=200)
        by_id = {str(p["_id"]): p for p in all_products}
        item_count = 0
        subtotal = 0.0
        for item in cart["items"]:
            prod = by_id.get(item["product_id"])
            if prod:
                qty = int(item.get("quantity", 1))
                item_count += qty
                subtotal += float(prod.get("price", 0)) * qty
        return {"item_count": item_count, "subtotal": round(subtotal, 2)}
