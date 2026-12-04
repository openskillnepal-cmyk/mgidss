# Changelog

## [0.1.0] - 2026-12-04 (Milestone 1: Project Foundation)
- Initialized Git repository and modular monolith directory structure.
- Added `AGENTS.md`, `README.md`, `.env.example`, `docker-compose.yml`, and Dockerfiles.
- Implemented FastAPI backend with Pydantic settings, SQLAlchemy 2.0, Alembic migration `0001_initial_foundation` (PostGIS + identity + baseline dashboard tables).
- Implemented Argon2id password hashing, HttpOnly cookie sessions, CSRF validation, login rate limiting, and audit logging.
- Implemented database-backed `/api/v1/health`, `/api/v1/auth/*`, and `/api/v1/dashboard/*` endpoints.
- Implemented Next.js TypeScript + Tailwind CSS frontend with Login page, authenticated App Shell, and live Dashboard.
- Added backend (`pytest`) and frontend (`vitest`) test suites.
