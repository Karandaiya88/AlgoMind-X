"""
get_current_user — FastAPI dependency for protected routes.

Validates the Bearer token server-side on every call (docs/Security.md
Section 4: "every DB query that returns user-scoped data MUST filter by
the authenticated user's ID/role server-side"). Never trusts a
frontend-only route guard.
"""

import uuid

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    unauthorized = HTTPException(
        status_code=401,
        detail={"error": {"code": "INVALID_CREDENTIALS", "message": "Invalid or missing authentication token"}},
    )

    if credentials is None:
        raise unauthorized

    user_id = decode_access_token(credentials.credentials)
    if user_id is None:
        raise unauthorized

    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError:
        raise unauthorized

    user = db.query(User).filter(User.id == user_uuid).first()
    if user is None:
        raise unauthorized

    return user


def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User | None:
    """
    Like get_current_user, but returns None instead of raising when no
    valid token is present — for endpoints that work anonymously but
    persist data (e.g. benchmark history) only when a user is logged in.
    An invalid/expired token is treated the same as no token (silently
    anonymous), not an error — the request itself is still valid.
    """
    if credentials is None:
        return None
    user_id = decode_access_token(credentials.credentials)
    if user_id is None:
        return None
    try:
        user_uuid = uuid.UUID(user_id)
    except ValueError:
        return None
    return db.query(User).filter(User.id == user_uuid).first()
