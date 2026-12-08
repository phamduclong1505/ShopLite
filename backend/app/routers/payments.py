"""Stripe Checkout (test mode).

Flow: POST /api/orders/{id}/checkout -> Stripe-hosted payment page -> Stripe calls
POST /api/payments/webhook (checkout.session.completed) -> order becomes `paid`.
The redirect back to the site is only for the UI; the webhook is the source of truth.
"""
import logging

import stripe
from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import Order, OrderStatus, User
from ..schemas import CheckoutOut

router = APIRouter(tags=["payments"])
log = logging.getLogger("shoplite.payments")


def _require_stripe():
    if not settings.stripe_secret_key:
        raise HTTPException(503, "Online payment is not configured")
    stripe.api_key = settings.stripe_secret_key


@router.post("/api/orders/{order_id}/checkout", response_model=CheckoutOut)
def create_checkout(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(404, "Order not found")
    if order.status != OrderStatus.pending:
        raise HTTPException(400, "Only pending orders can be paid")
    _require_stripe()
    session = stripe.checkout.Session.create(
        mode="payment",
        customer_email=user.email,
        client_reference_id=str(order.id),
        metadata={"order_id": str(order.id)},
        line_items=[{
            "quantity": i.quantity,
            "price_data": {"currency": "usd", "unit_amount": int(round(float(i.unit_price) * 100)),
                           "product_data": {"name": i.product.name}},
        } for i in order.items],
        success_url=f"{settings.frontend_url}/orders?paid={order.id}",
        cancel_url=f"{settings.frontend_url}/orders?cancelled={order.id}",
    )
    order.payment_ref = session.id
    db.commit()
    return CheckoutOut(checkout_url=session.url)


@router.post("/api/payments/webhook", include_in_schema=False)
async def stripe_webhook(request: Request, stripe_signature: str = Header(None), db: Session = Depends(get_db)):
    payload = await request.body()
    try:
        event = stripe.Webhook.construct_event(payload, stripe_signature, settings.stripe_webhook_secret)
    except (ValueError, stripe.SignatureVerificationError):
        log.warning("Rejected webhook with invalid signature")
        raise HTTPException(400, "Invalid signature")

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        order = db.scalar(select(Order).where(Order.payment_ref == session["id"]))
        if order and order.status == OrderStatus.pending and session.get("payment_status") == "paid":
            order.status = OrderStatus.paid
            db.commit()
            log.info("Order %s marked paid (session %s)", order.id, session["id"])
        elif not order:
            log.warning("Webhook for unknown session %s", session["id"])
    return {"received": True}
