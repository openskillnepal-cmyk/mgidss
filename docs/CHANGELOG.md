# Changelog

## [0.4.0] - 2026-12-04 (Milestone 4: Current-Data Research Agent)
- Added Alembic migration `0004_m4_research_agent` (`research_runs` expanded, `research_run_sources`, `research_run_errors`, `ai_providers`, `ai_execution_logs`).
- Implemented replaceable `BaseAIProvider` (`OllamaAIProvider`, `DeterministicNoAIProvider`) and `BaseSearchProvider` (`RSSFeedSearchProvider`, `PublicWebSearchProvider`).
- Implemented 17-step Current-Data Research Agent (`backend/app/research/agent.py`) enforcing the 12-month preferred period, historical labelling, geographic relevance, deduplication, conflict detection, explainable confidence rubric, and explicit limitation reporting.
- Added `/api/v1/research-runs/*` and `/api/v1/evidence/{id}/approve|reject` endpoints.
- Implemented `/research` frontend workspace for launching research runs, inspecting run sources/errors/limitations, and approving/rejecting evidence.
- Expanded backend `pytest` suite (14/14 passing) and frontend `vitest` suite (5/5 passing).

## [0.3.0] - 2026-12-04 (Milestone 3: Data Management and Evidence Foundation)
- Added Alembic migration `0003_m3_data_evidence` (`data_sources`, `project_sources`, expanded `imported_documents`, `imported_datasets`, `dataset_records`, expanded `evidence_records`, `evidence_geographies`).
- Implemented `StorageBackend` / `LocalStorageBackend` abstraction in `backend/app/core/storage.py`.
- Implemented `/api/v1/sources`, `/api/v1/imports`, `/api/v1/datasets`, and `/api/v1/evidence` with PDF/DOCX/TXT/CSV/XLSX/JSON extraction, SHA-256 duplicate detection, dataset row validation/preview, and authenticated file downloads.
- Implemented `/sources` Data Management & Evidence Registry UI and wired Project Workspace Sources and Data tabs to live backend APIs.
- Expanded backend `pytest` suite (12/12 passing) and frontend `vitest` suite (4/4 passing).

## [0.2.0] - 2026-12-04 (Milestone 2: Research Project Management)
- Added Alembic migration `0002_m2_projects_geography` with `geographic_entities`, `geographic_boundaries` (PostGIS `geometry(Geometry, 4326)` + GIST index), `geographic_relationships`, expanded `research_projects`, `research_project_geographies`, `research_objectives`, `research_questions`, and `research_topics`.
- Implemented `/api/v1/geographies` and `/api/v1/projects` REST endpoints with CSRF and session authentication.
- Implemented dynamic 12-month preceding evidence period calculation (`calculate_default_evidence_period` and `computeTwelveMonthWindow`) without hardcoded years.
- Implemented Next.js `/projects` (search, status filter, project creation modal with inline geography creation) and `/projects/[id]` 9-tab Research Project Workspace.
- Expanded backend `pytest` suite (8/8 passing) and frontend `vitest` suite (3/3 passing).

## [0.1.0] - 2026-12-04 (Milestone 1: Project Foundation)
- Initialized Git repository and modular monolith directory structure.
- Added `AGENTS.md`, `README.md`, `.env.example`, `docker-compose.yml`, and Dockerfiles.
- Implemented FastAPI backend with Pydantic settings, SQLAlchemy 2.0, Alembic migration `0001_initial_foundation` (PostGIS + identity + baseline dashboard tables).
- Implemented Argon2id password hashing, HttpOnly cookie sessions, CSRF validation, login rate limiting, and audit logging.
- Implemented database-backed `/api/v1/health`, `/api/v1/auth/*`, and `/api/v1/dashboard/*` endpoints.
- Implemented Next.js TypeScript + Tailwind CSS frontend with Login page, authenticated App Shell, and live Dashboard.
- Added backend (`pytest`) and frontend (`vitest`) test suites.
