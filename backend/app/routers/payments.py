"""Payment: bank transfer only.

- Bank transfer (VietQR): customer scans a QR whose description is the order code (SL<id>).
  SePay watches the shop's bank account and POSTs each incoming transfer to /api/payments/sepay/webhook;
  if the description contains the code and the amount is enough, the order becomes `paid`.
"""
import hmac
import logging
import re
import urllib.parse
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import Order, OrderStatus, PaymentMethod, User
from ..schemas import BankTransferInfo

router = APIRouter(tags=["payments"])
log = logging.getLogger("shoplite.payments")


def _own_pending_order(db: Session, order_id: int, user: User, method: PaymentMethod) -> Order:
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(404, "Order not found")
    if order.payment_method != method.value:
        raise HTTPException(400, f"Order payment method is {order.payment_method}")
    if order.status != OrderStatus.pending:
        raise HTTPException(400, "Order is not awaiting payment")
    return order


def _amount_vnd(order: Order) -> int:
    return int(round(float(order.total)))


def _mark_paid(db: Session, order: Order, ref: str) -> None:
    order.status = OrderStatus.paid
    order.payment_ref = ref
    order.paid_at = datetime.now(timezone.utc)
    db.commit()
    log.info("Order %s paid via %s (ref %s)", order.id, order.payment_method, ref)


# ------------------------------------------------------------------ Bank transfer (VietQR + SePay)
@router.get("/api/orders/{order_id}/bank-transfer", response_model=BankTransferInfo)
def bank_transfer_info(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = _own_pending_order(db, order_id, user, PaymentMethod.bank_transfer)
    if not (settings.bank_id and settings.bank_account_no):
        raise HTTPException(503, "Bank transfer is not configured")
    amount, content = _amount_vnd(order), order.payment_code
    qs = urllib.parse.urlencode({"amount": amount, "addInfo": content, "accountName": settings.bank_account_name})
    return BankTransferInfo(
        bank_id=settings.bank_id, account_no=settings.bank_account_no, account_name=settings.bank_account_name,
        amount=amount, content=content,
        qr_url=f"https://img.vietqr.io/image/{settings.bank_id}-{settings.bank_account_no}-compact2.png?{qs}")


@router.post("/api/payments/sepay/webhook", include_in_schema=False)
async def sepay_webhook(request: Request, authorization: str = Header(""), db: Session = Depends(get_db)):
    if not settings.sepay_api_key or not hmac.compare_digest(authorization, f"Apikey {settings.sepay_api_key}"):
        raise HTTPException(401, "Invalid API key")
    tx = await request.json()
    if tx.get("transferType") != "in":
        return {"success": True}
    text = f"{tx.get('code') or ''} {tx.get('content') or ''}"
    m = re.search(r"\bSL(\d+)\b", text, re.IGNORECASE)
    order = db.get(Order, int(m.group(1))) if m else None
    if not order or order.payment_method != PaymentMethod.bank_transfer.value:
        log.warning("SePay tx %s: no matching order in %r", tx.get("id"), text)
        return {"success": True}  # acknowledge so SePay doesn't retry forever; reconcile manually
    if order.status != OrderStatus.pending:
        log.info("SePay tx %s: order %s already %s", tx.get("id"), order.id, order.status.value)
        return {"success": True}
    if int(tx.get("transferAmount", 0)) < _amount_vnd(order):
        log.warning("SePay tx %s: order %s underpaid %s < %s", tx.get("id"), order.id,
                    tx.get("transferAmount"), _amount_vnd(order))
        return {"success": True}
    _mark_paid(db, order, f"sepay:{tx.get('id')}")
    return {"success": True}
