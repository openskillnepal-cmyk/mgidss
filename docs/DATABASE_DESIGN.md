# MGIDSS Database Design

## Engine & Extensions
- **Engine:** PostgreSQL 16
- **Extensions:** `postgis` (enabled in initial Alembic migration `0001_initial_foundation`), `uuid-ossp` / `pgcrypto` (UUID generation via Python `uuid.uuid4` + PostgreSQL `UUID(as_uuid=True)`).

## Milestone 1 Tables

### Identity & Audit
- `users`: `id` (UUID PK), `email` (unique indexed), `full_name`, `password_hash` (Argon2id/bcrypt), `role` (`admin` default, extensible), `is_active`, `created_at`, `updated_at`, `last_login_at`.
- `user_sessions`: `id` (UUID PK), `user_id` (FK → `users.id`), `token_hash` (SHA-256 of session token, unique indexed), `ip_address`, `user_agent`, `expires_at`, `revoked_at`, `created_at`.
- `audit_logs`: `id` (UUID PK), `user_id` (nullable FK → `users.id`), `action`, `resource_type`, `resource_id`, `details` (JSONB), `ip_address`, `created_at`.

### Dashboard-Supporting Core Tables (Baseline for Milestone 1)
To ensure all dashboard statistics are backed by real database queries (no hardcoded mockups), Milestone 1 also creates the baseline schema for:
- `research_projects`: `id`, `title`, `description`, `status`, `created_by`, `created_at`, `updated_at`
- `imported_documents`: `id`, `project_id`, `filename`, `file_type`, `status`, `created_at`
- `evidence_records`: `id`, `project_id`, `evidence_type`, `review_status`, `created_at`
- `research_runs`: `id`, `project_id`, `status`, `started_at`, `completed_at`, `created_at`
- `publications`: `id`, `project_id`, `title`, `publication_type`, `status`, `created_at`, `updated_at`
- `orders`: `id`, `order_number`, `status`, `payment_status`, `grand_total`, `created_at`
- `system_settings`: `key` (PK), `value` (JSONB), `updated_at`

Subsequent milestones (2–7) will expand these tables and add geography, sources, intelligence, and full commerce tables via Alembic migrations.
