from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.rate_limit import LoginRateLimiter
from app.core.security import (
    generate_csrf_token,
    generate_session_token,
    hash_password,
    hash_token,
    session_expiry_from_now,
    verify_password,
)
from app.models import AuditLog, User, UserSession

settings = get_settings()
login_rate_limiter = LoginRateLimiter(
    max_attempts=settings.LOGIN_RATE_LIMIT_MAX_ATTEMPTS,
    window_seconds=settings.LOGIN_RATE_LIMIT_WINDOW_SECONDS,
)


def authenticate_user(
    db: Session,
    email: str,
    password: str,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> tuple[User, str, str, datetime]:
    """Authenticate an administrator and create a server-side session."""
    normalized_email = email.strip().lower()
    rate_key = f"{ip_address or 'unknown'}:{normalized_email}"

    if login_rate_limiter.is_blocked(rate_key):
        db.add(
            AuditLog(
                action="auth.login_rate_limited",
                resource_type="user",
                details={"email": normalized_email},
                ip_address=ip_address,
            )
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Please try again later.",
        )

    user = db.scalar(select(User).where(User.email == normalized_email))
    if not user or not verify_password(password, user.password_hash):
        login_rate_limiter.record_failure(rate_key)
        db.add(
            AuditLog(
                user_id=user.id if user else None,
                action="auth.login_failed",
                resource_type="user",
                resource_id=str(user.id) if user else None,
                details={"email": normalized_email},
                ip_address=ip_address,
            )
        )
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive.",
        )

    login_rate_limiter.reset(rate_key)
    raw_token = generate_session_token()
    csrf_token = generate_csrf_token()
    expires_at = session_expiry_from_now(settings.SESSION_EXPIRE_HOURS)

    session_row = UserSession(
        user_id=user.id,
        token_hash=hash_token(raw_token),
        ip_address=ip_address,
        user_agent=user_agent,
        expires_at=expires_at,
    )
    user.last_login_at = datetime.now(timezone.utc)
    db.add(session_row)
    db.add(
        AuditLog(
            user_id=user.id,
            action="auth.login_succeeded",
            resource_type="user_session",
            details={"email": user.email},
            ip_address=ip_address,
        )
    )
    db.commit()
    db.refresh(user)

    return user, raw_token, csrf_token, expires_at


def get_user_by_session_token(db: Session, raw_token: str) -> tuple[User, UserSession] | None:
    """Validate an active, non-expired, non-revoked session token."""
    token_hash = hash_token(raw_token)
    now = datetime.now(timezone.utc)
    session_row = db.scalar(
        select(UserSession).where(
            UserSession.token_hash == token_hash,
            UserSession.revoked_at.is_(None),
        )
    )
    if not session_row:
        return None

    expires_at = session_row.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= now:
        return None

    user = db.scalar(select(User).where(User.id == session_row.user_id, User.is_active.is_(True)))
    if not user:
        return None

    return user, session_row


def revoke_session(db: Session, session_row: UserSession, ip_address: str | None = None) -> None:
    """Revoke a session and record logout in audit logs."""
    session_row.revoked_at = datetime.now(timezone.utc)
    db.add(
        AuditLog(
            user_id=session_row.user_id,
            action="auth.logout",
            resource_type="user_session",
            resource_id=str(session_row.id),
            ip_address=ip_address,
        )
    )
    db.commit()


def change_user_password(
    db: Session,
    user: User,
    current_session: UserSession,
    current_password: str,
    new_password: str,
    ip_address: str | None = None,
) -> None:
    """Verify current password, update hash, and revoke other active sessions."""
    if not verify_password(current_password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect.",
        )

    user.password_hash = hash_password(new_password)
    now = datetime.now(timezone.utc)
    db.execute(
        update(UserSession)
        .where(
            UserSession.user_id == user.id,
            UserSession.id != current_session.id,
            UserSession.revoked_at.is_(None),
        )
        .values(revoked_at=now)
    )
    db.add(
        AuditLog(
            user_id=user.id,
            action="auth.password_changed",
            resource_type="user",
            resource_id=str(user.id),
            ip_address=ip_address,
        )
    )
    db.commit()
