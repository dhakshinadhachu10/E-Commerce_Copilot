from app.ai.transformers.sentiment import analyze_sentiment
from app.core.exceptions import AppError
from app.repositories.product_repository import ProductRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ReviewCreate, ReviewListOut, ReviewOut, ReviewSummaryOut
from app.utils.object_id import to_object_id


def to_review_out(doc: dict) -> ReviewOut:
    return ReviewOut(
        id=str(doc["_id"]),
        product_id=doc["product_id"],
        user_id=doc["user_id"],
        user_name=doc.get("user_name", "Shopper"),
        rating=int(doc["rating"]),
        title=doc.get("title", ""),
        comment=doc.get("comment", ""),
        sentiment=doc.get("sentiment", "neutral"),
        sentiment_score=float(doc.get("sentiment_score", 0.0)),
        created_at=doc["created_at"],
    )


class ReviewService:
    def __init__(self, review_repo: ReviewRepository, product_repo: ProductRepository) -> None:
        self.review_repo = review_repo
        self.product_repo = product_repo

    async def list_product_reviews(self, product_id: str) -> ReviewListOut:
        to_object_id(product_id)
        docs = await self.review_repo.list_by_product(product_id)
        items = [to_review_out(d) for d in docs]
        summary = self._compute_summary(product_id, items)
        return ReviewListOut(items=items, summary=summary)

    async def create_review(self, product_id: str, user: dict, payload: ReviewCreate) -> ReviewOut:
        oid = to_object_id(product_id)
        product = await self.product_repo.get_by_id(oid)
        if product is None:
            raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)

        user_id = str(user["_id"])
        existing = await self.review_repo.find_by_user_and_product(user_id, product_id)
        if existing is not None:
            raise AppError("DUPLICATE_REVIEW", "You have already reviewed this product.", status_code=409)

        sentiment = analyze_sentiment(f"{payload.title} {payload.comment}", rating=payload.rating)
        doc = await self.review_repo.create(
            {
                "product_id": product_id,
                "user_id": user_id,
                "user_name": user.get("name", "Shopper"),
                "rating": payload.rating,
                "title": payload.title.strip(),
                "comment": payload.comment.strip(),
                "sentiment": sentiment.label,
                "sentiment_score": sentiment.score,
            }
        )
        await self._sync_product_rating(product_id)
        return to_review_out(doc)

    async def delete_review(self, review_id: str, user: dict) -> None:
        oid = to_object_id(review_id, error_code="REVIEW_NOT_FOUND", message="Review not found.")
        doc = await self.review_repo.find_by_id(oid)
        if doc is None:
            raise AppError("REVIEW_NOT_FOUND", "Review not found.", status_code=404)
        if user.get("role") != "admin" and doc.get("user_id") != str(user["_id"]):
            raise AppError("FORBIDDEN", "You can only delete your own review.", status_code=403)
        await self.review_repo.delete_by_id(oid)
        await self._sync_product_rating(doc["product_id"])

    async def _sync_product_rating(self, product_id: str) -> None:
        docs = await self.review_repo.list_by_product(product_id)
        count = len(docs)
        avg = round(sum(int(d["rating"]) for d in docs) / count, 2) if count else 0.0
        await self.product_repo.update(to_object_id(product_id), {"rating": avg, "review_count": count})

    @staticmethod
    def _compute_summary(product_id: str, items: list[ReviewOut]) -> ReviewSummaryOut:
        dist = {str(star): 0 for star in range(1, 6)}
        sentiments = {"positive": 0, "neutral": 0, "negative": 0}
        for r in items:
            dist[str(r.rating)] = dist.get(str(r.rating), 0) + 1
            sentiments[r.sentiment] = sentiments.get(r.sentiment, 0) + 1
        total = len(items)
        avg = round(sum(r.rating for r in items) / total, 2) if total else 0.0
        return ReviewSummaryOut(
            product_id=product_id,
            average_rating=avg,
            total_reviews=total,
            rating_distribution=dist,
            sentiment_breakdown=sentiments,
        )
