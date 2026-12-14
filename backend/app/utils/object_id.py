from bson import ObjectId

from app.core.exceptions import AppError


def to_object_id(
    value: str,
    error_code: str = "PRODUCT_NOT_FOUND",
    message: str = "Product not found.",
    status_code: int = 404,
) -> ObjectId:
    if not ObjectId.is_valid(value):
        raise AppError(error_code, message, status_code=status_code)
    return ObjectId(value)
