# MGIDSS API Specification

Base URL: `/api/v1`

## Milestone 1 Endpoints
- `GET /api/v1/health` — API + PostgreSQL connectivity check.
- `POST /api/v1/auth/login`, `POST /api/v1/auth/logout`, `GET /api/v1/auth/me`, `POST /api/v1/auth/password-change`
- `GET /api/v1/dashboard/summary`, `GET /api/v1/dashboard/activity`

## Milestone 2 Endpoints

### Geography (`/api/v1/geographies`)
- `GET /api/v1/geographies` — Filter by `entity_type`, `country_code`, `parent_id`, `search`.
- `POST /api/v1/geographies` — Create hierarchical or custom geographic entity.
- `GET /api/v1/geographies/{geography_id}` — Get entity details.
- `PATCH /api/v1/geographies/{geography_id}` — Update entity.
- `GET /api/v1/geographies/{geography_id}/children` — List child entities.
- `GET /api/v1/geographies/{geography_id}/boundaries` — List GeoJSON/PostGIS boundaries.
- `POST /api/v1/geographies/{geography_id}/boundaries` — Attach GeoJSON boundary (populates PostGIS `geom` in PostgreSQL).
- `POST /api/v1/geographies/relationships` — Create non-tree geographic relationship.

### Research Projects (`/api/v1/projects`)
- `GET /api/v1/projects` — List projects with `status`, `search`, `limit`, `offset`.
- `POST /api/v1/projects` — Create project with dynamic 12-month default evidence period, geographies, objectives, questions, and topics.
- `GET /api/v1/projects/{project_id}` — Full project detail including linked geographies, objectives, questions, topics, and doc/evidence counts.
- `PATCH /api/v1/projects/{project_id}` — Update project scope, status, or evidence period.
- `DELETE /api/v1/projects/{project_id}` — Delete project and record audit event.
- `POST /api/v1/projects/{project_id}/geographies`, `DELETE /api/v1/projects/{project_id}/geographies/{geography_entity_id}`
- `POST/PATCH/DELETE /api/v1/projects/{project_id}/objectives`
- `POST/PATCH/DELETE /api/v1/projects/{project_id}/questions`
- `POST/DELETE /api/v1/projects/{project_id}/topics`
- `GET /api/v1/projects/{project_id}/activity` — Project-scoped audit activity history.

## Milestone 3 Endpoints

### Data Sources (`/api/v1/sources`)
- `GET /api/v1/sources`, `POST /api/v1/sources`, `GET /api/v1/sources/{source_id}`, `PATCH /api/v1/sources/{source_id}`, `DELETE /api/v1/sources/{source_id}`
- `POST /api/v1/sources/{source_id}/projects/{project_id}` — Link source to project.

### Document Imports (`/api/v1/imports`)
- `GET /api/v1/imports`, `POST /api/v1/imports/upload` (multipart PDF/DOCX/TXT/CSV/XLSX/JSON), `GET /api/v1/imports/{import_id}`
- `POST /api/v1/imports/{import_id}/retry` — Retry failed extraction.
- `GET /api/v1/imports/{import_id}/download` — Authenticated original file download.

### Datasets (`/api/v1/datasets`)
- `GET /api/v1/datasets`, `POST /api/v1/datasets/upload` (CSV/XLSX/JSON with column detection & row validation)
- `GET /api/v1/datasets/{dataset_id}/preview` — Preview imported & rejected rows.

### Evidence Registry (`/api/v1/evidence`)
- `GET /api/v1/evidence`, `POST /api/v1/evidence`, `GET /api/v1/evidence/{evidence_id}`, `PATCH /api/v1/evidence/{evidence_id}`, `DELETE /api/v1/evidence/{evidence_id}`
- `POST /api/v1/evidence/{evidence_id}/approve`, `POST /api/v1/evidence/{evidence_id}/reject` — Human verification & approval controls.

## Milestone 4 Endpoints

### Current-Data Research Agent (`/api/v1/research-runs`)
- `GET /api/v1/research-runs/ai-status` — Configured AI provider & Ollama availability.
- `POST /api/v1/research-runs` — Execute 12-month prioritized current-data research run.
- `GET /api/v1/research-runs`, `GET /api/v1/research-runs/{run_id}`, `POST /api/v1/research-runs/{run_id}/cancel`
- `GET /api/v1/research-runs/{run_id}/sources`, `GET /api/v1/research-runs/{run_id}/errors`
