import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from .config import settings

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:  # not a bcrypt hash, e.g. Google-only account
        return False


def create_access_token(subject: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    return jwt.encode({"sub": subject, "exp": expire}, settings.secret_key, algorithm=ALGORITHM)


def decode_token(token: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
    return None if payload.get("purpose") else payload.get("sub")  # reset tokens can't be used to log in


def _reset_fingerprint(hashed_password: str) -> str:
    # Changes whenever the password changes -> each reset link works only once.
    return hashlib.sha256(hashed_password.encode()).hexdigest()[:16]


def create_reset_token(user_id: int, hashed_password: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.reset_token_expire_minutes)
    payload = {"sub": str(user_id), "exp": expire, "purpose": "reset", "fp": _reset_fingerprint(hashed_password)}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def decode_reset_token(token: str) -> tuple[int, str] | None:
    try:
        p = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
    if p.get("purpose") != "reset":
        return None
    return int(p["sub"]), p.get("fp", "")


def reset_fingerprint_matches(hashed_password: str, fp: str) -> bool:
    return hmac.compare_digest(_reset_fingerprint(hashed_password), fp)
