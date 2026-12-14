from fastapi import APIRouter

from app.api.v1.routes import (
    admin,
    auth,
    cart,
    categories,
    chat,
    health,
    orders,
    payments,
    products,
    reviews,
    search,
    users,
    wishlist,
)

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(products.router)
api_router.include_router(categories.router)
api_router.include_router(cart.router)
api_router.include_router(orders.router)
api_router.include_router(wishlist.router)
api_router.include_router(reviews.router)
api_router.include_router(admin.router)
api_router.include_router(search.router)
api_router.include_router(chat.router)
api_router.include_router(payments.router)
