"""
Auth API — signup, login, current-user lookup (docs/API-spec.md Section 2).

Not yet implemented in this pass: OAuth (Google), refresh token rotation,
logout/session invalidation (docs/Security.md Section 3) — tracked as
follow-up, not silently skipped.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.auth import LoginRequest, SignupRequest, TokenResponse, UserResponse

router = APIRouter()


@router.post("/signup", response_model=TokenResponse, status_code=201)
def signup(request: SignupRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == request.email).first()
    if existing:
        raise HTTPException(
            status_code=409,
            detail={"error": {"code": "EMAIL_ALREADY_EXISTS", "message": "An account with this email already exists"}},
        )

    user = User(
        email=request.email,
        hashed_password=hash_password(request.password),
        name=request.name,
        role="student",
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    token = create_access_token(subject=str(user.id))
    return TokenResponse(access_token=token, user=UserResponse.model_validate({**user.__dict__, "id": str(user.id)}))


@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    invalid = HTTPException(
        status_code=401,
        detail={"error": {"code": "INVALID_CREDENTIALS", "message": "Incorrect email or password"}},
    )

    user = db.query(User).filter(User.email == request.email).first()
    if user is None or not verify_password(request.password, user.hashed_password):
        raise invalid

    token = create_access_token(subject=str(user.id))
    return TokenResponse(access_token=token, user=UserResponse.model_validate({**user.__dict__, "id": str(user.id)}))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return UserResponse.model_validate({**current_user.__dict__, "id": str(current_user.id)})
