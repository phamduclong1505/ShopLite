import logging

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import get_current_user
from ..models import UNUSABLE_PASSWORD, User
from ..config import settings
from ..emailer import send_email
from ..schemas import (AuthProviders, ForgotPassword, GoogleLogin, Message, PasswordChange, ProfileUpdate, ResetPassword, Token, UserCreate,
                       UserOut)
from ..security import (create_access_token, create_reset_token, decode_reset_token, hash_password,
                        reset_fingerprint_matches, verify_password)

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.scalar(select(User).where(User.email == data.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
    user = User(email=data.email, full_name=data.full_name, hashed_password=hash_password(data.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == form.username))
    if not user or not verify_password(form.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Incorrect email or password")
    return Token(access_token=create_access_token(str(user.id)))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.patch("/me", response_model=UserOut)
def update_profile(data: ProfileUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    user.full_name = data.full_name
    db.commit()
    db.refresh(user)
    return user


@router.post("/change-password", response_model=Message)
def change_password(data: PasswordChange, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if user.has_password and not verify_password(data.current_password, user.hashed_password):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Current password is incorrect")
    user.hashed_password = hash_password(data.new_password)
    db.commit()
    return Message(detail="Password changed")


@router.post("/forgot-password", response_model=Message)
def forgot_password(data: ForgotPassword, background: BackgroundTasks, db: Session = Depends(get_db)):
    # Same answer whether or not the email exists, so attackers can't probe for accounts.
    user = db.scalar(select(User).where(User.email == data.email))
    if user:
        token = create_reset_token(user.id, user.hashed_password)
        link = f"{settings.frontend_url}/reset-password?token={token}"
        background.add_task(send_email, user.email, "[ShopLite] Đặt lại mật khẩu",
                            f"Nhấn vào link sau để đặt lại mật khẩu (hết hạn sau "
                            f"{settings.reset_token_expire_minutes} phút):\n{link}\n\n"
                            "Nếu bạn không yêu cầu, hãy bỏ qua email này.")
    return Message(detail="If the email exists, a reset link has been sent")


@router.post("/reset-password", response_model=Message)
def reset_password(data: ResetPassword, db: Session = Depends(get_db)):
    decoded = decode_reset_token(data.token)
    user = db.get(User, decoded[0]) if decoded else None
    if not user or not reset_fingerprint_matches(user.hashed_password, decoded[1]):
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or expired reset link")
    user.hashed_password = hash_password(data.new_password)
    db.commit()
    return Message(detail="Password has been reset")


# ---------------------------------------------------------------- Google Sign-In
log = logging.getLogger("shoplite.auth")
GOOGLE_ISSUERS = {"accounts.google.com", "https://accounts.google.com"}


def verify_google_token(credential: str) -> dict:
    """Check signature, audience (our client id), issuer and expiry. Returns the token claims."""
    from google.auth.transport import requests as google_requests
    from google.oauth2 import id_token
    return id_token.verify_oauth2_token(credential, google_requests.Request(), settings.google_client_id)


@router.get("/providers", response_model=AuthProviders)
def providers():
    """Lets the frontend know which social logins are enabled (keeps config in one place)."""
    return AuthProviders(google_client_id=settings.google_client_id or None)


@router.post("/google", response_model=Token)
def google_login(data: GoogleLogin, db: Session = Depends(get_db)):
    if not settings.google_client_id:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Google login is not configured")
    try:
        claims = verify_google_token(data.credential)
    except ValueError as e:
        log.warning("Rejected Google token: %s", e)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid Google credential")
    if claims.get("iss") not in GOOGLE_ISSUERS:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid Google credential")
    if not claims.get("email_verified"):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Google email is not verified")

    sub, email = claims["sub"], claims["email"].lower()
    user = db.scalar(select(User).where(User.google_sub == sub))
    if not user:
        user = db.scalar(select(User).where(User.email == email))
        if user:  # existing email/password account: link it (Google verified the email)
            user.google_sub = sub
        else:
            user = User(email=email, full_name=claims.get("name") or email.split("@")[0],
                        hashed_password=UNUSABLE_PASSWORD, google_sub=sub)
            db.add(user)
        db.commit()
        db.refresh(user)
    return Token(access_token=create_access_token(str(user.id)))
