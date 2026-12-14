from bson import ObjectId
from fastapi import APIRouter, Depends

from app.core.dependencies import get_current_user
from app.core.exceptions import AppError
from app.database.mongodb import get_database
from app.repositories.product_repository import ProductRepository
from app.repositories.user_repository import UserRepository
from app.schemas.user import WishlistResponse
from app.services.product_service import to_product_out
from app.utils.object_id import to_object_id

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])


async def _build_wishlist_response(wishlist_ids: list[str], db) -> WishlistResponse:
    product_repo = ProductRepository(db)
    oids = [ObjectId(pid) for pid in wishlist_ids if ObjectId.is_valid(pid)]
    docs = await product_repo.get_many_by_ids(oids)
    items = [to_product_out(d).model_dump() for d in docs]
    return WishlistResponse(items=items, product_ids=[item["id"] for item in items])


@router.get("", response_model=WishlistResponse, summary="Get user wishlist")
async def get_wishlist(current_user: dict = Depends(get_current_user), db=Depends(get_database)):
    return await _build_wishlist_response(current_user.get("wishlist", []), db)


@router.post("/{product_id}", response_model=WishlistResponse, summary="Add product to wishlist")
async def add_to_wishlist(
    product_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_database),
):
    oid = to_object_id(product_id)
    product = await ProductRepository(db).get_by_id(oid)
    if product is None:
        raise AppError("PRODUCT_NOT_FOUND", "Product not found.", status_code=404)
    updated = await UserRepository(db).add_to_wishlist(current_user["_id"], product_id)
    wishlist_ids = updated.get("wishlist", []) if updated else []
    return await _build_wishlist_response(wishlist_ids, db)


@router.delete("/{product_id}", response_model=WishlistResponse, summary="Remove product from wishlist")
async def remove_from_wishlist(
    product_id: str,
    current_user: dict = Depends(get_current_user),
    db=Depends(get_database),
):
    to_object_id(product_id)
    updated = await UserRepository(db).remove_from_wishlist(current_user["_id"], product_id)
    wishlist_ids = updated.get("wishlist", []) if updated else []
    return await _build_wishlist_response(wishlist_ids, db)
