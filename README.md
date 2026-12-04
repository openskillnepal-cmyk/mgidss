# MGIDSS — Municipal Governance Intelligence and Decision Support System

AI-assisted governance research, evidence analysis, and publication platform designed to collect, verify, analyze, and transform real-world municipal and regional data into commercial-grade publications.

## Current Status
- **Active Milestone:** Milestone 1 — Project Foundation (Implemented)
- See [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md) for detailed milestone tracking.

## Tech Stack
- **Frontend:** Next.js (App Router), React, TypeScript, Tailwind CSS
- **Backend:** Python, FastAPI, Pydantic, SQLAlchemy, Alembic
- **Database:** PostgreSQL 16 + PostGIS 3.4
- **Local Infrastructure:** Docker & Docker Compose (with documented local PostgreSQL alternative)

## Quick Start (Docker Compose — Recommended)

1. **Copy environment configuration:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Update `SECRET_KEY`, `POSTGRES_PASSWORD`, and `ADMIN_PASSWORD` in `.env`.

2. **Start services:**
   ```powershell
   docker compose up --build
   ```

3. **Run database migrations & seed initial admin user:**
   ```powershell
   docker compose exec backend alembic upgrade head
   docker compose exec backend python -m app.core.seed
   ```

4. **Access the application:**
   - **Frontend:** http://localhost:3000
   - **Backend API:** http://localhost:8000/api/v1
   - **API Docs (Swagger):** http://localhost:8000/docs
   - **Health Check:** http://localhost:8000/api/v1/health

## Alternative Local Setup (Without Docker)
See [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) for running PostgreSQL/PostGIS, Python/FastAPI, and Node/Next.js directly on Windows.

## Repository Structure
- `frontend/` — Next.js TypeScript web application
- `backend/` — FastAPI modular monolith, Alembic migrations, and pytest suite
- `storage/` — Local file storage (`uploads/`, `publications/`, `backups/`)
- `infrastructure/` — Dockerfiles and deployment configs
- `docs/` — Architecture, database, API, security, and milestone documentation
- `scripts/` — Helper scripts for local setup and maintenance
