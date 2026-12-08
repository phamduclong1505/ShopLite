from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import OrderStatus, PaymentMethod, Role


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---- Auth / User ----
class UserCreate(BaseModel):
    email: EmailStr
    full_name: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=6)


class UserOut(ORM):
    id: int
    email: EmailStr
    full_name: str
    role: Role
    has_password: bool = True


class ProfileUpdate(BaseModel):
    full_name: str = Field(min_length=1, max_length=100)


class PasswordChange(BaseModel):
    current_password: str = ""  # may be empty when a Google-only account sets its first password
    new_password: str = Field(min_length=6)


class ForgotPassword(BaseModel):
    email: EmailStr


class ResetPassword(BaseModel):
    token: str
    new_password: str = Field(min_length=6)


class Message(BaseModel):
    detail: str


class GoogleLogin(BaseModel):
    credential: str  # ID token returned by Google Identity Services


class AuthProviders(BaseModel):
    google_client_id: str | None


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---- Category / Product ----
class CategoryCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class CategoryOut(ORM):
    id: int
    name: str


class ProductBase(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str = ""
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    image_url: str = ""
    category_id: int | None = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    price: float | None = Field(default=None, gt=0)
    stock: int | None = Field(default=None, ge=0)
    image_url: str | None = None
    category_id: int | None = None


class ProductOut(ORM, ProductBase):
    id: int
    category: CategoryOut | None = None


class Page(BaseModel):
    items: list[ProductOut]
    total: int
    page: int
    size: int


# ---- Orders ----
class OrderItemIn(BaseModel):
    product_id: int
    quantity: int = Field(gt=0)


class OrderCreate(BaseModel):
    items: list[OrderItemIn] = Field(min_length=1)
    shipping_address: str = Field(min_length=5)
    payment_method: PaymentMethod = PaymentMethod.cod


class OrderItemOut(ORM):
    product_id: int
    quantity: int
    unit_price: float
    product: ProductOut


class OrderOut(ORM):
    id: int
    status: OrderStatus
    total: float
    shipping_address: str
    payment_method: PaymentMethod
    paid_at: datetime | None = None
    created_at: datetime
    items: list[OrderItemOut]


class OrderStatusUpdate(BaseModel):
    status: OrderStatus


# ---- Reviews ----
class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=2000)


class ReviewUser(ORM):
    id: int
    full_name: str


class ReviewOut(ORM):
    id: int
    rating: int
    comment: str
    created_at: datetime
    user: ReviewUser


class ReviewSummary(BaseModel):
    average: float | None
    count: int
    items: list[ReviewOut]


# ---- Payments ----
class PaymentUrl(BaseModel):
    payment_url: str


class BankTransferInfo(BaseModel):
    bank_id: str
    account_no: str
    account_name: str
    amount: int
    content: str      # transfer description the customer must keep unchanged
    qr_url: str
