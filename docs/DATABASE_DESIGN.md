# MGIDSS Database Design

## Engine & Extensions
- **Engine:** PostgreSQL 16
- **Extensions:** `postgis` (enabled in `0001_initial_foundation`).

## Milestone 1 Tables (`0001_initial_foundation`)
- **Identity & Audit:** `users`, `user_sessions`, `audit_logs`
- **Baseline Dashboard Tables:** `research_projects`, `imported_documents`, `evidence_records`, `research_runs`, `publications`, `orders`, `system_settings`

## Milestone 2 Tables (`0002_m2_projects_geography`)

### Geography (Extensible Hierarchy & PostGIS)
- `geographic_entities`: `id` (UUID PK), `name`, `entity_type` (`country`, `province_state`, `district`, `municipality_city`, `ward`, `neighborhood`, `custom_area`), `code`, `country_code`, `admin_level`, `parent_id` (self-FK), `is_custom`, `description`, `metadata_json` (JSONB), `created_at`, `updated_at`.
- `geographic_boundaries`: `id` (UUID PK), `geographic_entity_id` (FK), `boundary_geojson` (JSONB), `geom` (PostGIS `geometry(Geometry, 4326)` with GIST spatial index `ix_geographic_boundaries_geom`), `centroid_lat`, `centroid_lon`, `source_name`, `created_at`.
- `geographic_relationships`: `id` (UUID PK), `parent_entity_id`, `child_entity_id`, `relationship_type` (`contains`, `overlaps`, etc.), unique constraint on `(parent_entity_id, child_entity_id, relationship_type)`.

### Research Project Management
- `research_projects` (expanded): `research_date`, `evidence_period_start` (default: 12 months preceding `research_date`), `evidence_period_end` (default: `research_date`), `is_custom_evidence_period`, `research_methodology`, `target_audience`, `intended_publication_type`, `is_comparative`.
- `research_project_geographies`: `id`, `project_id` (FK), `geographic_entity_id` (FK), `role` (`primary`, `comparison`, `secondary`), unique `(project_id, geographic_entity_id)`.
- `research_objectives`: `id`, `project_id` (FK), `title`, `description`, `priority`, `created_at`, `updated_at`.
- `research_questions`: `id`, `project_id` (FK), `question_text`, `topic`, `priority`, `status`, `created_at`, `updated_at`.
- `research_topics`: `id`, `project_id` (FK), `name`, `description`, `created_at`.

## Milestone 3 Tables (`0003_m3_data_evidence`)
- `data_sources`: Provenance, separate dates (`publication_date`, `data_period_start/end`, `last_updated_date`, `access_date`, `collection_date`), usage rights (`permits_analysis`, `permits_storage`, `permits_quotation`, `permits_redistribution`), and verification status.
- `project_sources`: Many-to-many link between `research_projects` and `data_sources`.
- `imported_documents` (expanded): `source_id`, `storage_key`, `file_size_bytes`, `file_hash` (SHA-256), `is_duplicate`, `duplicate_of_id`, `extracted_text`, `metadata_json`, `error_message`, `uploaded_by`, `processed_at`.
- `imported_datasets` & `dataset_records`: Structured dataset metadata, detected columns/dtypes, row counts (`row_count`, `valid_row_count`, `rejected_row_count`, `skipped_row_count`), `validation_errors_json`, and row-level `raw_data`/`normalized_data`/`row_hash`.
- `evidence_records` (expanded) & `evidence_geographies`: Traceable evidence linked to project, source, document/dataset, and multiple geographic entities, with `content_hash` and non-auto-upgraded `verification_status`.

## Milestone 4 Tables (`0004_m4_research_agent`)
- `research_runs` (expanded): `execution_date`, `preferred_period_start`, `preferred_period_end`, `search_plan_json`, `progress_stage`, `progress_percent`, `sources_discovered_count`, `sources_in_window_count`, `sources_outdated_count`, `evidence_extracted_count`, `limitations_json`, `initiated_by`.
- `research_run_sources`: Discovered/evaluated sources per run with `in_preferred_window`, `is_historical_or_outdated`, `is_duplicate`, `geographic_match`, and `retrieval_status`.
- `research_run_errors`: Explicit provider/retrieval errors per run.
- `ai_providers` & `ai_execution_logs`: AI provider availability and auditable execution/fallback logs.
