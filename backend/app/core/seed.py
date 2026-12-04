"""Seed the initial administrator account from environment variables."""

import sys

from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models import AuditLog, User


def seed_admin() -> None:
    settings = get_settings()
    if not settings.ADMIN_PASSWORD:
        print("ADMIN_PASSWORD is not set in environment; skipping admin seed.", file=sys.stderr)
        return

    with SessionLocal() as db:
        existing = db.scalar(select(User).where(User.email == settings.ADMIN_EMAIL.lower()))
        if existing:
            print(f"Admin user already exists: {existing.email}")
            return

        admin = User(
            email=settings.ADMIN_EMAIL.lower(),
            full_name=settings.ADMIN_FULL_NAME,
            password_hash=hash_password(settings.ADMIN_PASSWORD),
            role="admin",
            is_active=True,
        )
        db.add(admin)
        db.flush()

        db.add(
            AuditLog(
                user_id=admin.id,
                action="admin.seeded",
                resource_type="user",
                resource_id=str(admin.id),
                details={"email": admin.email},
            )
        )
        db.commit()
        print(f"Seeded initial admin user: {admin.email}")


if __name__ == "__main__":
    seed_admin()
