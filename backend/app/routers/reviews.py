from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session, joinedload

from ..database import get_db
from ..deps import get_current_user
from ..models import Order, OrderItem, OrderStatus, Product, Review, User
from ..schemas import ReviewCreate, ReviewOut, ReviewSummary

router = APIRouter(prefix="/api/products/{product_id}/reviews", tags=["reviews"])


@router.get("", response_model=ReviewSummary)
def list_reviews(product_id: int, db: Session = Depends(get_db)):
    avg, count = db.execute(
        select(func.avg(Review.rating), func.count(Review.id)).where(Review.product_id == product_id)).one()
    items = db.scalars(select(Review).options(joinedload(Review.user))
                       .where(Review.product_id == product_id).order_by(Review.created_at.desc())).all()
    return ReviewSummary(average=round(float(avg), 2) if avg is not None else None, count=count, items=items)


@router.post("", response_model=ReviewOut, status_code=201)
def create_review(product_id: int, data: ReviewCreate, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product or not product.is_active:
        raise HTTPException(404, "Product not found")
    bought = db.scalar(select(exists().where(
        OrderItem.product_id == product_id, OrderItem.order_id == Order.id,
        Order.user_id == user.id, Order.status != OrderStatus.cancelled)))
    if not bought:
        raise HTTPException(403, "Only customers who bought this product can review it")
    if db.scalar(select(Review).where(Review.product_id == product_id, Review.user_id == user.id)):
        raise HTTPException(409, "You already reviewed this product")
    review = Review(product_id=product_id, user_id=user.id, rating=data.rating, comment=data.comment)
    db.add(review)
    db.commit()
    db.refresh(review)
    return review
