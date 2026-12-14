from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.dependencies import get_current_user
from app.database.mongodb import get_database
from app.repositories.order_repository import OrderRepository
from app.services.payment_service import PaymentService

router = APIRouter(prefix="/payments", tags=["Payments"])


class CreateIntentRequest(BaseModel):
    amount: float = Field(gt=0)
    currency: str = "INR"


class ConfirmIntentRequest(BaseModel):
    payment_intent_id: str
    order_id: str | None = None


def get_payment_service(db=Depends(get_database)) -> PaymentService:
    return PaymentService(OrderRepository(db))


@router.post("/intent", summary="Create a checkout payment intent")
async def create_payment_intent(
    payload: CreateIntentRequest,
    current_user: dict = Depends(get_current_user),
    service: PaymentService = Depends(get_payment_service),
):
    result = await service.create_intent(payload.amount, payload.currency)
    return {
        "payment_intent_id": result.payment_intent_id,
        "amount": result.amount,
        "currency": result.currency,
        "status": result.status,
        "client_secret": result.client_secret,
    }


@router.post("/confirm", summary="Confirm a checkout payment intent")
async def confirm_payment_intent(
    payload: ConfirmIntentRequest,
    current_user: dict = Depends(get_current_user),
    service: PaymentService = Depends(get_payment_service),
):
    return await service.confirm_intent(payload.payment_intent_id, payload.order_id)
