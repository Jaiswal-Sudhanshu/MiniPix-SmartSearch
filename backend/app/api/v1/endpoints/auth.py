"""Authentication endpoints: register, login, refresh token."""
from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.security import create_access_token, decode_token
from app.db.session import get_db
from app.middleware.rate_limiter import limiter
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse, UserResponse
from app.services.auth_service import AuthService
from fastapi import Request

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("10/minute")
def register(request: Request, payload: RegisterRequest, db: Session = Depends(get_db)):
    """Create a new user account. Passwords are bcrypt-hashed before storage."""
    user = AuthService(db).register(payload.email, payload.full_name, payload.password)
    return UserResponse(id=str(user.id), email=user.email, full_name=user.full_name, is_active=user.is_active)


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate with email/password and receive a JWT access + refresh token pair."""
    user = AuthService(db).authenticate(payload.email, payload.password)
    return AuthService.issue_tokens(user)


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest):
    """Exchange a valid refresh token for a new access token."""
    try:
        decoded = decode_token(payload.refresh_token)
        if decoded.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")

    new_access_token = create_access_token(subject=decoded["sub"])
    return TokenResponse(access_token=new_access_token, refresh_token=payload.refresh_token)
