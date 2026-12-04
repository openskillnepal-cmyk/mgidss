export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_active: boolean;
  last_login_at: string | null;
  created_at: string;
}

export interface LoginResponse {
  user: UserProfile;
  csrf_token: string;
  expires_at: string;
}

export interface DashboardSummary {
  total_projects: number;
  active_projects: number;
  completed_projects: number;
  awaiting_review_projects: number;
  total_imported_documents: number;
  total_evidence_records: number;
  research_tasks_in_progress: number;
  completed_research_reports: number;
  published_publications: number;
  draft_publications: number;
  total_orders: number;
  pending_orders: number;
  recorded_sales: string | number;
}

export interface ActivityItem {
  id: string;
  user_id: string | null;
  actor_name: string | null;
  action: string;
  resource_type: string;
  resource_id: string | null;
  details: Record<string, unknown> | null;
  created_at: string;
}

export interface HealthStatus {
  status: string;
  service: string;
  environment: string;
  database: string;
}

export type GeographyEntityType =
  | "country"
  | "province_state"
  | "district"
  | "municipality_city"
  | "ward"
  | "neighborhood"
  | "custom_area";

export interface GeographicEntity {
  id: string;
  name: string;
  entity_type: GeographyEntityType | string;
  code: string | null;
  country_code: string | null;
  admin_level: number | null;
  parent_id: string | null;
  is_custom: boolean;
  description: string | null;
  metadata_json: Record<string, unknown> | null;
  created_at: string;
  updated_at: string;
}

export interface GeographicEntityCreateInput {
  name: string;
  entity_type: GeographyEntityType;
  code?: string | null;
  country_code?: string | null;
  parent_id?: string | null;
  is_custom?: boolean;
  description?: string | null;
}

export type ProjectStatus =
  | "Draft"
  | "Ready for Research"
  | "Researching"
  | "Data Review"
  | "Analysis"
  | "Awaiting Approval"
  | "Publication Draft"
  | "Completed"
  | "Archived";

export interface ProjectGeographyLink {
  id: string;
  project_id: string;
  geographic_entity_id: string;
  role: "primary" | "comparison" | "secondary" | string;
  entity_name: string | null;
  entity_type: string | null;
  country_code: string | null;
  created_at: string;
}

export interface ResearchObjective {
  id: string;
  project_id: string;
  title: string;
  description: string | null;
  priority: number;
  created_at: string;
  updated_at: string;
}

export interface ResearchQuestion {
  id: string;
  project_id: string;
  question_text: string;
  topic: string | null;
  priority: number;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface ResearchTopic {
  id: string;
  project_id: string;
  name: string;
  description: string | null;
  created_at: string;
}

export interface ResearchProjectSummary {
  id: string;
  title: string;
  description: string | null;
  status: ProjectStatus | string;
  research_date: string;
  evidence_period_start: string;
  evidence_period_end: string;
  is_custom_evidence_period: boolean;
  research_methodology: string | null;
  target_audience: string | null;
  intended_publication_type: string | null;
  is_comparative: boolean;
  created_by: string | null;
  created_at: string;
  updated_at: string;
}

export interface ResearchProjectDetail extends ResearchProjectSummary {
  geographies: ProjectGeographyLink[];
  objectives: ResearchObjective[];
  questions: ResearchQuestion[];
  topics: ResearchTopic[];
  imported_documents_count: number;
  evidence_records_count: number;
}

export interface ResearchProjectCreateInput {
  title: string;
  description?: string | null;
  status?: ProjectStatus;
  research_date?: string;
  evidence_period_start?: string;
  evidence_period_end?: string;
  is_custom_evidence_period?: boolean;
  research_methodology?: string | null;
  target_audience?: string | null;
  intended_publication_type?: string | null;
  is_comparative?: boolean;
  geographies?: { geographic_entity_id: string; role: "primary" | "comparison" | "secondary" }[];
  objectives?: { title: string; description?: string | null; priority?: number }[];
  questions?: { question_text: string; topic?: string | null; priority?: number }[];
  topics?: { name: string; description?: string | null }[];
}

export interface DataSource {
  id: string;
  name: string;
  publisher: string | null;
  source_type: string;
  description: string | null;
  source_url: string | null;
  document_reference: string | null;
  geographic_entity_id: string | null;
  geographic_coverage_text: string | null;
  publication_date: string | null;
  data_period_start: string | null;
  data_period_end: string | null;
  last_updated_date: string | null;
  access_date: string | null;
  collection_date: string | null;
  license_name: string | null;
  permission_status: string;
  usage_restrictions: string | null;
  permits_analysis: boolean;
  permits_storage: boolean;
  permits_quotation: boolean;
  permits_redistribution: boolean;
  verification_status: string;
  credibility_notes: string | null;
  project_ids: string[];
  metadata_warnings: string[];
  created_at: string;
  updated_at: string;
}

export interface ImportedDocument {
  id: string;
  project_id: string | null;
  source_id: string | null;
  filename: string;
  file_type: string;
  file_size_bytes: number;
  file_hash: string | null;
  is_duplicate: boolean;
  duplicate_of_id: string | null;
  status: string;
  extracted_text: string | null;
  metadata_json: Record<string, unknown> | null;
  error_message: string | null;
  processed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ImportedDataset {
  id: string;
  project_id: string | null;
  source_id: string | null;
  name: string;
  description: string | null;
  file_type: string;
  file_hash: string;
  file_size_bytes: number;
  row_count: number;
  valid_row_count: number;
  rejected_row_count: number;
  skipped_row_count: number;
  columns_json: { name: string; dtype: string }[] | null;
  validation_errors_json: { row_index: number; error: string }[] | null;
  geographic_coverage_text: string | null;
  temporal_coverage_start: string | null;
  temporal_coverage_end: string | null;
  status: string;
  created_at: string;
  updated_at: string;
}

export interface DatasetRecord {
  id: string;
  dataset_id: string;
  row_index: number;
  raw_data: Record<string, unknown>;
  normalized_data: Record<string, unknown> | null;
  row_hash: string;
  is_valid: boolean;
  validation_error: string | null;
  created_at: string;
}

export interface DatasetPreview {
  dataset: ImportedDataset;
  preview_rows: DatasetRecord[];
}

export interface EvidenceRecord {
  id: string;
  project_id: string | null;
  source_id: string | null;
  document_id: string | null;
  dataset_id: string | null;
  title: string;
  description: string | null;
  evidence_type: string;
  extracted_content: string;
  supporting_reference: string | null;
  publication_date: string | null;
  data_period_start: string | null;
  data_period_end: string | null;
  collection_method: string;
  verification_status: string;
  review_status: string;
  confidence_level: string;
  confidence_justification: string | null;
  limitations_notes: string | null;
  content_hash: string | null;
  is_potential_duplicate: boolean;
  geographic_entity_ids: string[];
  created_at: string;
  updated_at: string;
}

export interface ResearchRun {
  id: string;
  project_id: string | null;
  status: string;
  execution_date: string;
  preferred_period_start: string | null;
  preferred_period_end: string | null;
  search_plan_json: {
    project_title?: string;
    geographies?: string[];
    preferred_period_start?: string;
    preferred_period_end?: string;
    queries?: string[];
  } | null;
  progress_stage: string;
  progress_percent: number;
  sources_discovered_count: number;
  sources_in_window_count: number;
  sources_outdated_count: number;
  evidence_extracted_count: number;
  limitations_json: string[] | null;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ResearchRunSource {
  id: string;
  run_id: string;
  source_id: string | null;
  title: string;
  url: string | null;
  provider_name: string;
  source_type: string;
  publication_date: string | null;
  in_preferred_window: boolean;
  is_historical_or_outdated: boolean;
  is_duplicate: boolean;
  geographic_match: boolean;
  retrieval_status: string;
  notes: string | null;
  created_at: string;
}

export interface ResearchRunError {
  id: string;
  run_id: string;
  stage: string;
  provider_name: string | null;
  target_url: string | null;
  error_message: string;
  created_at: string;
}

export interface AIProviderStatus {
  configured_provider: string;
  ollama_available: boolean;
  fallback_active: boolean;
}
