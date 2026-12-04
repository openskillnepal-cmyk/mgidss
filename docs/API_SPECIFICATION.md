# MGIDSS API Specification

Base URL: `/api/v1`

## Milestone 1 Endpoints

### Health
- `GET /api/v1/health` — Returns service status and live PostgreSQL/PostGIS connectivity check.

### Authentication (`/api/v1/auth`)
- `POST /api/v1/auth/login` — Authenticates administrator email/password, enforces login rate limiting, issues HttpOnly session cookie + CSRF token, logs audit event.
- `POST /api/v1/auth/logout` — Revokes current session in `user_sessions` and clears cookie.
- `GET /api/v1/auth/me` — Returns current authenticated user profile.
- `POST /api/v1/auth/password-change` — Changes authenticated administrator password (verifying current password and revoking other sessions).

### Dashboard (`/api/v1/dashboard`)
- `GET /api/v1/dashboard/summary` — Returns real database counts:
  - `total_projects`, `active_projects`, `completed_projects`, `awaiting_review_projects`
  - `total_imported_documents`, `total_evidence_records`
  - `research_tasks_in_progress`, `completed_research_reports`
  - `published_publications`, `draft_publications`
  - `total_orders`, `pending_orders`, `recorded_sales`
- `GET /api/v1/dashboard/activity` — Returns recent `audit_logs` entries with actor, action, resource, and timestamp.
