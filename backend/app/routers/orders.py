from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..database import get_db
from ..emailer import order_confirmation, send_email
from ..deps import get_current_user, require_admin
from datetime import datetime, timezone

from ..models import Order, OrderItem, OrderStatus, Product, User
from ..schemas import OrderCreate, OrderOut, OrderStatusUpdate

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.post("", response_model=OrderOut, status_code=201)
def create_order(data: OrderCreate, background: BackgroundTasks, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    """Create an order atomically: validate stock, decrement it, compute total."""
    order = Order(user_id=user.id, shipping_address=data.shipping_address,
                  payment_method=data.payment_method.value)
    total = 0.0
    for line in data.items:
        product = db.get(Product, line.product_id, with_for_update=True)  # row lock (PostgreSQL)
        if not product or not product.is_active:
            db.rollback()
            raise HTTPException(404, f"Product {line.product_id} not found")
        if product.stock < line.quantity:
            db.rollback()
            raise HTTPException(400, f"Not enough stock for '{product.name}' (available: {product.stock})")
        product.stock -= line.quantity
        order.items.append(OrderItem(product_id=product.id, quantity=line.quantity, unit_price=product.price))
        total += float(product.price) * line.quantity
    order.total = round(total, 2)
    db.add(order)
    db.commit()
    db.refresh(order)
    background.add_task(send_email, user.email, *order_confirmation(order))
    return order


@router.get("/me", response_model=list[OrderOut])
def my_orders(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.created_at.desc())).all()


@router.get("", response_model=list[OrderOut], dependencies=[Depends(require_admin)])
def all_orders(db: Session = Depends(get_db)):
    items = selectinload(Order.items).joinedload(OrderItem.product).joinedload(Product.category)
    return db.scalars(select(Order).options(items).order_by(Order.created_at.desc())).all()


@router.patch("/{order_id}/status", response_model=OrderOut, dependencies=[Depends(require_admin)])
def update_status(order_id: int, data: OrderStatusUpdate, db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    if order.status == OrderStatus.cancelled:
        raise HTTPException(400, "Order already cancelled")
    if data.status == OrderStatus.cancelled:  # restock
        for item in order.items:
            item.product.stock += item.quantity
    if data.status == OrderStatus.paid and not order.paid_at:  # manual bank check
        order.paid_at = datetime.now(timezone.utc)
    order.status = data.status
    db.commit()
    db.refresh(order)
    return order


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_my_order(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(404, "Order not found")
    if order.status != OrderStatus.pending:
        raise HTTPException(400, "Only pending orders can be cancelled")
    for item in order.items:
        item.product.stock += item.quantity
    order.status = OrderStatus.cancelled
    db.commit()
    db.refresh(order)
    return order


@router.get("/{order_id}", response_model=OrderOut)
def get_my_order(order_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or (order.user_id != user.id and user.role.value != "admin"):
        raise HTTPException(404, "Order not found")
    return order
