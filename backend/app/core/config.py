from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_ENV: str = "development"
    APP_NAME: str = "MGIDSS"
    DEBUG: bool = False

    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    SECRET_KEY: str = "dev-insecure-secret-change-in-production"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    ADMIN_EMAIL: str = "admin@mgidss.local"
    ADMIN_FULL_NAME: str = "MGIDSS Administrator"
    ADMIN_PASSWORD: str = ""

    SESSION_COOKIE_NAME: str = "mgidss_session"
    CSRF_COOKIE_NAME: str = "mgidss_csrf"
    SESSION_EXPIRE_HOURS: int = 24
    SESSION_COOKIE_SECURE: bool = False
    LOGIN_RATE_LIMIT_MAX_ATTEMPTS: int = 5
    LOGIN_RATE_LIMIT_WINDOW_SECONDS: int = 300

    DATABASE_URL: str = "postgresql+psycopg://mgidss:mgidss_dev_password@localhost:5432/mgidss"
    STORAGE_ROOT: str = "./storage"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
