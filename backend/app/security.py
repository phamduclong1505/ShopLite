import hashlib
import hmac
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from .config import settings

ALGORITHM = "HS256"


# ---------- Password ----------

def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), hashed.encode())
    except ValueError:  # not a bcrypt hash, e.g. Google-only account
        return False


# ---------- JWT helpers ----------

def _encode(payload: dict, minutes: int) -> str:
    payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=minutes)
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def _decode(token: str) -> dict:
    try:
        return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return {}


# ---------- Login token ----------

def create_access_token(subject: str) -> str:
    return _encode({"sub": subject}, settings.access_token_expire_minutes)


def decode_token(token: str) -> str | None:
    p = _decode(token)
    return None if p.get("purpose") else p.get("sub")  # reset tokens can't be used to log in


# ---------- Password-reset token (single use) ----------

def _fingerprint(hashed_password: str) -> str:
    # Changes whenever the password changes -> each reset link works only once.
    return hashlib.sha256(hashed_password.encode()).hexdigest()[:16]


def create_reset_token(user_id: int, hashed_password: str) -> str:
    payload = {"sub": str(user_id), "purpose": "reset", "fp": _fingerprint(hashed_password)}
    return _encode(payload, settings.reset_token_expire_minutes)


def decode_reset_token(token: str) -> tuple[int, str] | None:
    p = _decode(token)
    return (int(p["sub"]), p.get("fp", "")) if p.get("purpose") == "reset" else None


def reset_fingerprint_matches(hashed_password: str, fp: str) -> bool:
    return hmac.compare_digest(_fingerprint(hashed_password), fp)
