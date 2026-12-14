from app.ai.recommendation.recommender import HybridRecommender
from app.core.exceptions import AppError
from app.repositories.product_repository import ProductRepository
from app.schemas.search import RecommendationResponse
from app.services.product_service import to_product_out
from app.utils.object_id import to_object_id


class RecommendationService:
    def __init__(self, product_repo: ProductRepository) -> None:
        self.product_repo = product_repo
        self.recommender = HybridRecommender()

    async def similar_to_product(self, product_id: str, limit: int = 4) -> RecommendationResponse:
        anchor = await self.product_repo.get_by_id(to_object_id(product_id))
        if anchor is None:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)
        candidates = await self.product_repo.list_all(limit=200)
        recommended = self.recommender.recommend_similar(anchor, candidates, limit=limit)
        return RecommendationResponse(items=[to_product_out(p) for p in recommended], strategy="hybrid_similarity")

    async def popular(self, limit: int = 6) -> RecommendationResponse:
        candidates = await self.product_repo.list_all(limit=200)
        recommended = self.recommender.recommend_popular(candidates, limit=limit)
        return RecommendationResponse(items=[to_product_out(p) for p in recommended], strategy="popularity")
