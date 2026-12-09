"""Authentication endpoints: POST /api/v1/auth/login and GET /api/v1/auth/me."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from backend.auth import (
    create_access_token,
    get_current_user,
    get_db,
    verify_password,
)
from backend.config import Settings
from backend.errors import APIError
from backend.models import User
from backend.schemas import LoginRequest, LoginResponse, UserProfile

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _to_user_profile(user: User) -> UserProfile:
    return UserProfile(
        user_id=user.user_id,
        username=user.username,
        full_name=user.full_name,
        role=user.role,
    )


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Authenticate username/password with bcrypt and issue a signed JWT."""
    user = db.query(User).filter(User.username == payload.username).first()
    if user is None or not verify_password(payload.password, user.password_hash):
        raise APIError(401, "UNAUTHORIZED", "Invalid username or password.")
    if not user.is_active:
        raise APIError(401, "UNAUTHORIZED", "User account is disabled.")

    settings: Settings = request.app.state.settings
    token, expires_in = create_access_token(user, settings)
    return LoginResponse(
        access_token=token,
        token_type="bearer",
        expires_in_seconds=expires_in,
        user=_to_user_profile(user),
    )


@router.get("/me", response_model=UserProfile)
def get_me(current_user: User = Depends(get_current_user)) -> UserProfile:
    """Return profile of the currently authenticated staff member."""
    return _to_user_profile(current_user)
