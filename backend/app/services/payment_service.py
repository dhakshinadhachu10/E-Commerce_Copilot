import uuid
from dataclasses import dataclass

from app.core.exceptions import AppError
from app.repositories.order_repository import OrderRepository
from app.utils.object_id import to_object_id


@dataclass
class PaymentIntentResult:
    payment_intent_id: str
    amount: float
    currency: str
    status: str
    client_secret: str


class PaymentService:
    """Handles checkout payment intents and confirmations (sandbox/Stripe-compatible)."""

    def __init__(self, order_repo: OrderRepository | None = None) -> None:
        self.order_repo = order_repo

    async def create_intent(self, amount: float, currency: str = "INR") -> PaymentIntentResult:
        if amount <= 0:
            raise AppError("INVALID_AMOUNT", "Payment amount must be greater than zero.", status_code=400)
        intent_id = f"pi_{uuid.uuid4().hex[:16]}"
        return PaymentIntentResult(
            payment_intent_id=intent_id,
            amount=round(amount, 2),
            currency=currency.upper(),
            status="requires_confirmation",
            client_secret=f"{intent_id}_secret_{uuid.uuid4().hex[:10]}",
        )

    async def confirm_intent(self, payment_intent_id: str, order_id: str | None = None) -> dict:
        if not payment_intent_id.startswith("pi_"):
            raise AppError("INVALID_PAYMENT_INTENT", "Invalid payment intent identifier.", status_code=400)
        if order_id and self.order_repo is not None:
            oid = to_object_id(order_id, error_code="ORDER_NOT_FOUND", message="Order not found.")
            await self.order_repo.update_payment(oid, "paid", payment_intent_id)
        return {"payment_intent_id": payment_intent_id, "status": "succeeded"}
