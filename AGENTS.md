# AGENTS.md — MGIDSS Development Rules

This repository implements **MGIDSS (Municipal Governance Intelligence and Decision Support System)** per [Project Development document.txt](./Project%20Development%20document.txt).

## 1. Architecture & Scope Rules
- **Modular Monolith:** Keep clear boundaries between `frontend/`, `backend/app/api/`, `services/`, `repositories/`, `models/`, `schemas/`, `research/`, `intelligence/`, `publications/`, and `commerce/`. Do not introduce microservices for the MVP.
- **MVP Scope Only:** Do not build deferred features (public registration, multi-tenant workspaces, paid payment gateways, enterprise RBAC hierarchies, mobile apps, or unauthorized social-media scraping).
- **Extensible Data Model:** Keep `users`, `user_sessions`, and `audit_logs` clean and extensible for future multi-user/role support.

## 2. Research & Data Integrity Rules
- **No Fabricated Data:** Never fabricate sources, citations, statistics, URLs, or findings.
- **Real Database Records:** Dashboard metrics, project lists, and activity feeds must query real PostgreSQL records — never hardcode static mockup numbers.
- **No Fake UI Actions:** Every visible button and navigation link must either execute a real action or clearly indicate its upcoming milestone state without faking success.

## 3. Security & Configuration
- **No Hardcoded Secrets:** All credentials, database URLs, and signing keys must come from environment variables (`.env` locally, never committed).
- **Migrations Only:** All schema changes must use Alembic migrations under `backend/migrations/`. Never rely on manual production schema edits.
- **Auth & Sessions:** Use Argon2/bcrypt password hashing, HttpOnly session cookies, session expiry, login rate limiting, and audit logging.

## 4. Development & Documentation Workflow
- Implement milestones **sequentially** (Milestone 1 → 8) and keep the application runnable after every milestone.
- Run automated tests (`pytest` for backend, `npm test` / `npm run build` for frontend) after changes.
- Update `docs/IMPLEMENTATION_STATUS.md` and `docs/CHANGELOG.md` at the end of every milestone.
