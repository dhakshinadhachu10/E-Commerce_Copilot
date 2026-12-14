from app.ai.inference.predictor import predictor
from app.ai.vector_store.mongo_vector_store import MongoVectorStore
from app.repositories.product_repository import ProductRepository
from app.schemas.search import SearchResultItem, SemanticSearchRequest, SemanticSearchResponse
from app.services.product_service import to_product_out


class SearchService:
    """Hybrid keyword + semantic vector search service powered by NLP query parsing."""

    def __init__(self, product_repo: ProductRepository) -> None:
        self.product_repo = product_repo
        self.vector_store = MongoVectorStore()

    async def semantic_search(self, payload: SemanticSearchRequest) -> SemanticSearchResponse:
        parsed = predictor.predict(payload.query)
        category = payload.category or parsed.entities.get("category")
        max_price = payload.max_price if payload.max_price is not None else parsed.entities.get("max_price")
        min_price = parsed.entities.get("min_price")

        candidates = await self.product_repo.list_all(limit=200)
        filtered = candidates
        if category:
            cat_matches = [p for p in filtered if (p.get("category") or "").lower() == category.lower()]
            if cat_matches:
                filtered = cat_matches
        if max_price is not None:
            filtered = [p for p in filtered if float(p.get("price", 0)) <= float(max_price)]
        if min_price is not None:
            filtered = [p for p in filtered if float(p.get("price", 0)) >= float(min_price)]

        query_text = parsed.search_terms or payload.query
        ranked = self.vector_store.score_documents(query_text, filtered)
        results = [
            SearchResultItem(product=to_product_out(doc), score=score, matched_by="hybrid")
            for doc, score in ranked[: payload.limit]
        ]

        return SemanticSearchResponse(
            query=payload.query,
            parsed_intent=parsed.intent,
            extracted_entities=parsed.entities,
            items=results,
        )
