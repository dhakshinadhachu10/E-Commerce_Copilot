from typing import Any

from app.ai.embeddings.embedder import cosine_similarity, embed_text
from app.ai.vector_store.mongo_vector_store import product_to_text


class HybridRecommender:
    """Recommends products combining semantic similarity, category affinity, price proximity, and rating."""

    def recommend_similar(
        self,
        anchor: dict[str, Any],
        candidates: list[dict[str, Any]],
        limit: int = 4,
    ) -> list[dict[str, Any]]:
        anchor_id = str(anchor.get("_id", ""))
        anchor_vec = anchor.get("embedding") or embed_text(product_to_text(anchor))
        anchor_price = float(anchor.get("price", 0) or 0)
        anchor_cat = (anchor.get("category") or "").lower()
        anchor_brand = (anchor.get("brand") or "").lower()

        scored: list[tuple[dict[str, Any], float]] = []
        for cand in candidates:
            if str(cand.get("_id", "")) == anchor_id:
                continue
            cand_vec = cand.get("embedding") or embed_text(product_to_text(cand))
            sim = max(0.0, cosine_similarity(anchor_vec, cand_vec))
            cat_bonus = 0.25 if (cand.get("category") or "").lower() == anchor_cat else 0.0
            brand_bonus = 0.1 if (cand.get("brand") or "").lower() == anchor_brand else 0.0
            cand_price = float(cand.get("price", 0) or 0)
            price_diff = abs(cand_price - anchor_price) / max(anchor_price, 1.0)
            price_bonus = max(0.0, 0.15 * (1.0 - min(price_diff, 1.0)))
            rating_bonus = min(0.15, float(cand.get("rating", 0) or 0) / 5.0 * 0.15)
            score = sim * 0.55 + cat_bonus + brand_bonus + price_bonus + rating_bonus
            scored.append((cand, score))

        scored.sort(key=lambda x: x[1], reverse=True)
        return [item for item, _ in scored[:limit]]

    def recommend_popular(self, candidates: list[dict[str, Any]], limit: int = 6) -> list[dict[str, Any]]:
        ranked = sorted(
            candidates,
            key=lambda p: (float(p.get("rating", 0) or 0), int(p.get("review_count", 0) or 0), int(p.get("stock", 0) or 0)),
            reverse=True,
        )
        return ranked[:limit]
