# MGIDSS Deployment & Local Setup Guide

## Option 1: Docker Desktop + Docker Compose (Recommended)

### Prerequisites (Windows)
1. Install **Docker Desktop for Windows** (with WSL 2 backend enabled).
2. Ensure `docker compose version` works in PowerShell.

### Steps
```powershell
Copy-Item .env.example .env
# Edit .env to set SECRET_KEY, POSTGRES_PASSWORD, ADMIN_PASSWORD
docker compose up --build -d
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.core.seed
```

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000/api/v1`
- Health Check: `http://localhost:8000/api/v1/health`

---

## Option 2: Local Windows Setup (Without Docker)

### Prerequisites (Windows)
1. **Python 3.12+** (from python.org, with `pip` and added to `PATH`).
2. **Node.js 20+** and `npm`.
3. **PostgreSQL 16 + PostGIS 3.4** (via PostgreSQL Windows installer + Stack Builder PostGIS).

### Steps
1. Create database `mgidss` and enable PostGIS:
   ```sql
   CREATE DATABASE mgidss;
   \c mgidss
   CREATE EXTENSION IF NOT EXISTS postgis;
   ```
2. Configure `.env` with `DATABASE_URL=postgresql+psycopg://mgidss:YOUR_PASS@localhost:5432/mgidss`.
3. Backend setup:
   ```powershell
   cd backend
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   alembic upgrade head
   python -m app.core.seed
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```
4. Frontend setup (new terminal):
   ```powershell
   cd frontend
   npm install
   npm run dev
   ```
