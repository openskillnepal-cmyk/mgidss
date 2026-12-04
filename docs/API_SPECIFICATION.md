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
