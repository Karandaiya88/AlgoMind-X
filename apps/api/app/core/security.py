"""
Security utilities — password hashing (bcrypt, used directly — see note
below) and JWT token creation/verification (docs/Security.md Section 3).

Note: this uses the `bcrypt` library directly rather than passlib's
bcrypt wrapper. passlib 1.7.4 has a known incompatibility with bcrypt
>=4.1 (passlib's backend-detection routine calls a removed `__about__`
attribute, which then cascades into a "password cannot be longer than
72 bytes" error on every hash() call, even for normal passwords).
Verified during testing — see PR notes / commit history. Calling bcrypt
directly sidesteps the whole compatibility surface.

Token lifetimes are short-lived access + longer refresh, per
docs/Security.md Section 3 — refresh-token rotation isn't implemented
yet (no refresh endpoint in this pass); the access token expiry itself
is enforced.
"""

from datetime import datetime, timedelta, timezone

import bcrypt
from jose import JWTError, jwt

from app.core.config import settings

ALGORITHM = "HS256"
_BCRYPT_MAX_BYTES = 72  # bcrypt's own input limit — enforced explicitly below


def hash_password(password: str) -> str:
    password_bytes = password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))


def create_access_token(subject: str) -> str:
    """`subject` is the user's id (as a string)."""
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_ACCESS_EXPIRY_MINUTES)
    payload = {"sub": subject, "exp": expire, "type": "access"}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)


def decode_access_token(token: str) -> str | None:
    """Returns the user id (subject) if the token is valid, else None.
    Never raises — callers check for None and respond 401."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            return None
        return payload.get("sub")
    except JWTError:
        return None
