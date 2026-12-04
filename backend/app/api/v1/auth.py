from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import User, UserSession
from app.schemas.auth import (
    LoginRequest,
    LoginResponse,
    MessageResponse,
    PasswordChangeRequest,
    UserResponse,
)
from app.services.auth_service import authenticate_user, change_user_password, revoke_session

router = APIRouter(prefix="/auth", tags=["auth"])
settings = get_settings()


@router.post("/login", response_model=LoginResponse)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Authenticate administrator and issue HttpOnly session cookie + CSRF cookie."""
    client_ip = request.client.host if request.client else None
    user_agent = request.headers.get("user-agent")

    user, raw_token, csrf_token, expires_at = authenticate_user(
        db=db,
        email=payload.email,
        password=payload.password,
        ip_address=client_ip,
        user_agent=user_agent,
    )

    max_age = settings.SESSION_EXPIRE_HOURS * 3600
    response.set_cookie(
        key=settings.SESSION_COOKIE_NAME,
        value=raw_token,
        httponly=True,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite="lax",
        max_age=max_age,
        path="/",
    )
    response.set_cookie(
        key=settings.CSRF_COOKIE_NAME,
        value=csrf_token,
        httponly=False,
        secure=settings.SESSION_COOKIE_SECURE,
        samesite="lax",
        max_age=max_age,
        path="/",
    )

    return LoginResponse(
        user=UserResponse.model_validate(user),
        csrf_token=csrf_token,
        expires_at=expires_at,
    )


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    response: Response,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Revoke current session and clear cookies."""
    _, session_row = current
    client_ip = request.client.host if request.client else None
    revoke_session(db, session_row, ip_address=client_ip)

    response.delete_cookie(key=settings.SESSION_COOKIE_NAME, path="/")
    response.delete_cookie(key=settings.CSRF_COOKIE_NAME, path="/")
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserResponse)
def me(current_user: User = Depends(get_current_user)) -> UserResponse:
    """Return the currently authenticated user."""
    return UserResponse.model_validate(current_user)


@router.post("/password-change", response_model=MessageResponse)
def password_change(
    payload: PasswordChangeRequest,
    request: Request,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    """Change the authenticated administrator's password."""
    user, session_row = current
    client_ip = request.client.host if request.client else None
    change_user_password(
        db=db,
        user=user,
        current_session=session_row,
        current_password=payload.current_password,
        new_password=payload.new_password,
        ip_address=client_ip,
    )
    return MessageResponse(message="Password updated successfully.")
