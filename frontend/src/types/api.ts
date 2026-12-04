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
