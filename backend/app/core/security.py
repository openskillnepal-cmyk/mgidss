import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from pwdlib import PasswordHash

password_hasher = PasswordHash.recommended()


def hash_password(password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return password_hasher.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    """Verify a plaintext password against a stored Argon2id hash."""
    return password_hasher.verify(plain_password, password_hash)


def generate_session_token() -> str:
    """Generate a cryptographically secure random session token."""
    return secrets.token_urlsafe(32)


def generate_csrf_token() -> str:
    """Generate a CSRF token for cookie-authenticated requests."""
    return secrets.token_urlsafe(24)


def hash_token(token: str) -> str:
    """Hash a session token with SHA-256 before storing in the database."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def session_expiry_from_now(hours: int) -> datetime:
    """Return a timezone-aware UTC expiry timestamp."""
    return datetime.now(timezone.utc) + timedelta(hours=hours)
