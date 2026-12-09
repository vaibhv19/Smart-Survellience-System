"""Bcrypt password verification, JWT generation, and FastAPI auth dependencies."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Iterator, Optional

from fastapi import Depends, Query, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from backend.config import Settings
from backend.errors import APIError
from backend.models import User

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
_bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(plain_password: str) -> str:
    """Return a bcrypt hash of ``plain_password``."""
    return _pwd_context.hash(plain_password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify ``plain_password`` against a stored bcrypt hash."""
    return _pwd_context.verify(plain_password, password_hash)


def create_access_token(user: User, settings: Settings) -> tuple[str, int]:
    """Generate signed JWT token carrying sub, username, role, and expiry."""
    expires_delta = timedelta(seconds=settings.jwt_expire_seconds)
    expire_at = datetime.now(timezone.utc) + expires_delta
    payload = {
        "sub": user.user_id,
        "username": user.username,
        "role": user.role,
        "exp": expire_at,
    }
    token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
    return token, settings.jwt_expire_seconds


def decode_access_token(token: str, settings: Settings) -> dict:
    """Validate and decode a Bearer JWT token."""
    try:
        return jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except JWTError as exc:
        raise APIError(401, "UNAUTHORIZED", "Invalid or expired authentication token.") from exc


def get_db(request: Request) -> Iterator[Session]:
    """Yield a scoped SQLAlchemy session attached to the FastAPI app state."""
    session_factory = request.app.state.session_factory
    db: Session = session_factory()
    try:
        yield db
    finally:
        db.close()


def _resolve_user_from_token(token: Optional[str], request: Request, db: Session) -> User:
    if not token:
        raise APIError(401, "UNAUTHORIZED", "Missing Bearer authentication token.")
    settings: Settings = request.app.state.settings
    payload = decode_access_token(token, settings)
    user_id = payload.get("sub")
    if not user_id:
        raise APIError(401, "UNAUTHORIZED", "Authentication token missing subject claim.")
    user = db.get(User, str(user_id))
    if user is None or not user.is_active:
        raise APIError(401, "UNAUTHORIZED", "Authenticated user account is inactive or missing.")
    return user


def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Authenticate a request using Authorization: Bearer <jwt>."""
    token = credentials.credentials if credentials is not None else None
    return _resolve_user_from_token(token, request, db)


def get_media_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
    token: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
) -> User:
    """Authenticate media requests via Bearer header or optional ?token=<jwt> query param."""
    raw_token = credentials.credentials if credentials is not None else token
    return _resolve_user_from_token(raw_token, request, db)


def require_reviewer(current_user: User = Depends(get_current_user)) -> User:
    """Allow both ADMIN and OPERATOR roles to triage potential violations."""
    if current_user.role not in ("ADMIN", "OPERATOR"):
        raise APIError(403, "FORBIDDEN", "Reviewer privileges (ADMIN or OPERATOR) required.")
    return current_user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Restrict administrative endpoints (e.g., pipeline control) to ADMIN role."""
    if current_user.role != "ADMIN":
        raise APIError(403, "FORBIDDEN", "Administrator role required for this action.")
    return current_user
