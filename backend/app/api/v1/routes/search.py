from fastapi import APIRouter, Depends, Query

from app.database.mongodb import get_database
from app.repositories.product_repository import ProductRepository
from app.schemas.search import RecommendationResponse, SemanticSearchRequest, SemanticSearchResponse
from app.services.recommendation_service import RecommendationService
from app.services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Search & Recommendations"])


def get_search_service(db=Depends(get_database)) -> SearchService:
    return SearchService(ProductRepository(db))


def get_recommendation_service(db=Depends(get_database)) -> RecommendationService:
    return RecommendationService(ProductRepository(db))


@router.post("/semantic", response_model=SemanticSearchResponse, summary="Hybrid semantic + NLP product search")
async def semantic_search(
    payload: SemanticSearchRequest,
    service: SearchService = Depends(get_search_service),
):
    return await service.semantic_search(payload)


@router.get("/recommendations/popular", response_model=RecommendationResponse, summary="Popular product recommendations")
async def popular_recommendations(
    limit: int = Query(6, ge=1, le=20),
    service: RecommendationService = Depends(get_recommendation_service),
):
    return await service.popular(limit=limit)


@router.get(
    "/recommendations/{product_id}",
    response_model=RecommendationResponse,
    summary="Similar product recommendations",
)
async def similar_recommendations(
    product_id: str,
    limit: int = Query(4, ge=1, le=12),
    service: RecommendationService = Depends(get_recommendation_service),
):
    return await service.similar_to_product(product_id, limit=limit)
