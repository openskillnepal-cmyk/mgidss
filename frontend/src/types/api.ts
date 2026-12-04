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
