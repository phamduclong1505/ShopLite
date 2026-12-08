"""Vietnamese payment methods.

- COD: nothing online; admin marks the order `paid` when the shipper collects cash.
- Bank transfer (VietQR): customer scans a QR whose description is the order code (SL<id>).
  SePay watches the shop's bank account and POSTs each incoming transfer to /api/payments/sepay/webhook;
  if the description contains the code and the amount is enough, the order becomes `paid`.
- VNPay: redirect to VNPay; VNPay calls the IPN URL server-to-server (source of truth), then sends the
  browser back to /api/payments/vnpay/return, which only verifies and redirects to the frontend.
"""
import hashlib
import hmac
import logging
import re
import time
import urllib.parse
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import settings
from ..database import get_db
from ..deps import get_current_user
from ..models import Order, OrderStatus, PaymentMethod, User
from ..schemas import BankTransferInfo, PaymentUrl

router = APIRouter(tags=["payments"])
log = logging.getLogger("shoplite.payments")
VN_TZ = timezone(timedelta(hours=7))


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


# ------------------------------------------------------------------ VNPay
def _vnp_sign(params: dict) -> str:
    data = "&".join(f"{k}={urllib.parse.quote_plus(str(v))}" for k, v in sorted(params.items()))
    return hmac.new(settings.vnpay_hash_secret.encode(), data.encode(), hashlib.sha512).hexdigest()


def _vnp_verify(query: dict) -> bool:
    received = query.get("vnp_SecureHash", "")
    params = {k: v for k, v in query.items()
              if k.startswith("vnp_") and k not in ("vnp_SecureHash", "vnp_SecureHashType")}
    return bool(settings.vnpay_hash_secret) and hmac.compare_digest(_vnp_sign(params), received.lower())


@router.post("/api/orders/{order_id}/vnpay", response_model=PaymentUrl)
def vnpay_create(order_id: int, request: Request, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    order = _own_pending_order(db, order_id, user, PaymentMethod.vnpay)
    if not (settings.vnpay_tmn_code and settings.vnpay_hash_secret):
        raise HTTPException(503, "VNPay is not configured")
    now = datetime.now(VN_TZ)
    txn_ref = f"{order.id}-{int(time.time())}"  # unique per attempt; VNPay rejects reused refs
    ip = (request.headers.get("x-forwarded-for") or (request.client.host if request.client else "127.0.0.1"))
    params = {
        "vnp_Version": "2.1.0", "vnp_Command": "pay", "vnp_TmnCode": settings.vnpay_tmn_code,
        "vnp_Amount": _amount_vnd(order) * 100, "vnp_CurrCode": "VND", "vnp_TxnRef": txn_ref,
        "vnp_OrderInfo": f"Thanh toan don hang {order.payment_code}", "vnp_OrderType": "other",
        "vnp_Locale": "vn", "vnp_ReturnUrl": f"{settings.api_url}/api/payments/vnpay/return",
        "vnp_IpAddr": ip.split(",")[0].strip(),
        "vnp_CreateDate": now.strftime("%Y%m%d%H%M%S"),
        "vnp_ExpireDate": (now + timedelta(minutes=15)).strftime("%Y%m%d%H%M%S"),
    }
    order.payment_ref = txn_ref
    db.commit()
    query = urllib.parse.urlencode(sorted(params.items()))
    return PaymentUrl(payment_url=f"{settings.vnpay_url}?{query}&vnp_SecureHash={_vnp_sign(params)}")


@router.get("/api/payments/vnpay/ipn", include_in_schema=False)
def vnpay_ipn(request: Request, db: Session = Depends(get_db)):
    """Server-to-server callback. Response codes follow the VNPay spec."""
    q = dict(request.query_params)
    if not _vnp_verify(q):
        return {"RspCode": "97", "Message": "Invalid signature"}
    order = db.scalar(select(Order).where(Order.payment_ref == q.get("vnp_TxnRef")))
    if not order:
        return {"RspCode": "01", "Message": "Order not found"}
    if int(q.get("vnp_Amount", 0)) != _amount_vnd(order) * 100:
        return {"RspCode": "04", "Message": "Invalid amount"}
    if order.status != OrderStatus.pending:
        return {"RspCode": "02", "Message": "Order already confirmed"}
    if q.get("vnp_ResponseCode") == "00" and q.get("vnp_TransactionStatus") == "00":
        _mark_paid(db, order, q["vnp_TxnRef"])
    else:
        log.info("VNPay payment failed for order %s: code %s", order.id, q.get("vnp_ResponseCode"))
    return {"RspCode": "00", "Message": "Confirm Success"}


@router.get("/api/payments/vnpay/return", include_in_schema=False)
def vnpay_return(request: Request, db: Session = Depends(get_db)):
    """Browser lands here after VNPay. Only shows the result; the IPN updates the order."""
    q = dict(request.query_params)
    order = db.scalar(select(Order).where(Order.payment_ref == q.get("vnp_TxnRef")))
    oid = order.id if order else ""
    ok = _vnp_verify(q) and q.get("vnp_ResponseCode") == "00"
    return RedirectResponse(f"{settings.frontend_url}/orders?{'paid' if ok else 'failed'}={oid}")
