"""Send email via SMTP; falls back to logging when SMTP is not configured (dev/test)."""
import logging
import smtplib
from email.message import EmailMessage

from .config import settings

log = logging.getLogger("shoplite.email")


def send_email(to: str, subject: str, body: str) -> None:
    if not settings.smtp_host:
        log.info("EMAIL (not sent, SMTP not configured) to=%s subject=%s\n%s", to, subject, body)
        return
    msg = EmailMessage()
    msg["From"], msg["To"], msg["Subject"] = settings.smtp_from, to, subject
    msg.set_content(body)
    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as s:
            s.starttls()
            if settings.smtp_user:
                s.login(settings.smtp_user, settings.smtp_password)
            s.send_message(msg)
        log.info("Email sent to=%s subject=%s", to, subject)
    except Exception:  # never break the request because of email
        log.exception("Failed to send email to=%s", to)


def order_confirmation(order) -> tuple[str, str]:
    lines = "\n".join(f"- {i.product.name} x {i.quantity} @ ${float(i.unit_price):.2f}" for i in order.items)
    return (f"[ShopLite] Xác nhận đơn hàng #{order.id}",
            f"Cảm ơn bạn đã đặt hàng!\n\nĐơn #{order.id}\n{lines}\n\nTổng: ${float(order.total):.2f}\n"
            f"Giao tới: {order.shipping_address}\n\nXem đơn: {settings.frontend_url}/orders")
