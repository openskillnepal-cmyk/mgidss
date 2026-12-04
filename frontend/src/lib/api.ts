import type {
  AIProviderStatus,
  ActivityItem,
  DashboardSummary,
  DataSource,
  DatasetPreview,
  EvidenceRecord,
  GeographicEntity,
  GeographicEntityCreateInput,
  HealthStatus,
  ImportedDataset,
  ImportedDocument,
  LoginResponse,
  ResearchObjective,
  ResearchProjectCreateInput,
  ResearchProjectDetail,
  ResearchProjectSummary,
  ResearchQuestion,
  ResearchRun,
  ResearchRunError,
  ResearchRunSource,
  ResearchTopic,
  UserProfile,
} from "@/types/api";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

function getCookie(name: string): string | null {
  if (typeof document === "undefined") return null;
  const match = document.cookie.match(new RegExp(`(^| )${name}=([^;]+)`));
  return match ? decodeURIComponent(match[2]) : null;
}

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const method = (init.method || "GET").toUpperCase();
  const headers = new Headers(init.headers);
  const isFormData = typeof FormData !== "undefined" && init.body instanceof FormData;
  if (!isFormData && !headers.has("Content-Type") && init.body) {
    headers.set("Content-Type", "application/json");
  }
  if (["POST", "PUT", "PATCH", "DELETE"].includes(method)) {
    const csrf = getCookie("mgidss_csrf");
    if (csrf) {
      headers.set("X-CSRF-Token", csrf);
    }
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers,
    credentials: "include",
  });

  if (!res.ok) {
    let detail = `Request failed with status ${res.status}`;
    try {
      const body = await res.json();
      if (body && typeof body.detail === "string") {
        detail = body.detail;
      }
    } catch {
      // ignore non-JSON error body
    }
    throw new ApiError(detail, res.status);
  }

  return (await res.json()) as T;
}

export const api = {
  health: () => request<HealthStatus>("/health"),
  login: (email: string, password: string) =>
    request<LoginResponse>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    }),
  logout: () => request<{ message: string }>("/auth/logout", { method: "POST" }),
  me: () => request<UserProfile>("/auth/me"),
  changePassword: (current_password: string, new_password: string) =>
    request<{ message: string }>("/auth/password-change", {
      method: "POST",
      body: JSON.stringify({ current_password, new_password }),
    }),
  dashboardSummary: () => request<DashboardSummary>("/dashboard/summary"),
  dashboardActivity: (limit = 15) =>
    request<ActivityItem[]>(`/dashboard/activity?limit=${limit}`),

  // Geographies
  listGeographies: (params?: { entity_type?: string; country_code?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.entity_type) q.set("entity_type", params.entity_type);
    if (params?.country_code) q.set("country_code", params.country_code);
    if (params?.search) q.set("search", params.search);
    const qs = q.toString();
    return request<GeographicEntity[]>(`/geographies${qs ? `?${qs}` : ""}`);
  },
  createGeography: (input: GeographicEntityCreateInput) =>
    request<GeographicEntity>("/geographies", {
      method: "POST",
      body: JSON.stringify(input),
    }),

  // Research Projects
  listProjects: (params?: { status?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.status) q.set("status", params.status);
    if (params?.search) q.set("search", params.search);
    const qs = q.toString();
    return request<ResearchProjectSummary[]>(`/projects${qs ? `?${qs}` : ""}`);
  },
  createProject: (input: ResearchProjectCreateInput) =>
    request<ResearchProjectDetail>("/projects", {
      method: "POST",
      body: JSON.stringify(input),
    }),
  getProject: (id: string) => request<ResearchProjectDetail>(`/projects/${id}`),
  updateProject: (id: string, patch: Record<string, unknown>) =>
    request<ResearchProjectDetail>(`/projects/${id}`, {
      method: "PATCH",
      body: JSON.stringify(patch),
    }),
  deleteProject: (id: string) =>
    request<{ message: string }>(`/projects/${id}`, { method: "DELETE" }),

  addProjectGeography: (
    projectId: string,
    geographic_entity_id: string,
    role: "primary" | "comparison" | "secondary"
  ) =>
    request<ResearchProjectDetail>(`/projects/${projectId}/geographies`, {
      method: "POST",
      body: JSON.stringify({ geographic_entity_id, role }),
    }),
  removeProjectGeography: (projectId: string, geographicEntityId: string) =>
    request<ResearchProjectDetail>(`/projects/${projectId}/geographies/${geographicEntityId}`, {
      method: "DELETE",
    }),

  addObjective: (projectId: string, input: { title: string; description?: string; priority?: number }) =>
    request<ResearchObjective>(`/projects/${projectId}/objectives`, {
      method: "POST",
      body: JSON.stringify(input),
    }),
  deleteObjective: (projectId: string, objectiveId: string) =>
    request<{ message: string }>(`/projects/${projectId}/objectives/${objectiveId}`, {
      method: "DELETE",
    }),

  addQuestion: (
    projectId: string,
    input: { question_text: string; topic?: string; priority?: number }
  ) =>
    request<ResearchQuestion>(`/projects/${projectId}/questions`, {
      method: "POST",
      body: JSON.stringify(input),
    }),
  deleteQuestion: (projectId: string, questionId: string) =>
    request<{ message: string }>(`/projects/${projectId}/questions/${questionId}`, {
      method: "DELETE",
    }),

  addTopic: (projectId: string, input: { name: string; description?: string }) =>
    request<ResearchTopic>(`/projects/${projectId}/topics`, {
      method: "POST",
      body: JSON.stringify(input),
    }),
  deleteTopic: (projectId: string, topicId: string) =>
    request<{ message: string }>(`/projects/${projectId}/topics/${topicId}`, {
      method: "DELETE",
    }),

  getProjectActivity: (projectId: string, limit = 30) =>
    request<ActivityItem[]>(`/projects/${projectId}/activity?limit=${limit}`),

  // Data Sources
  listSources: (params?: { project_id?: string; source_type?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.project_id) q.set("project_id", params.project_id);
    if (params?.source_type) q.set("source_type", params.source_type);
    if (params?.search) q.set("search", params.search);
    const qs = q.toString();
    return request<DataSource[]>(`/sources${qs ? `?${qs}` : ""}`);
  },
  createSource: (input: Record<string, unknown>) =>
    request<DataSource>("/sources", {
      method: "POST",
      body: JSON.stringify(input),
    }),
  updateSource: (id: string, patch: Record<string, unknown>) =>
    request<DataSource>(`/sources/${id}`, {
      method: "PATCH",
      body: JSON.stringify(patch),
    }),
  deleteSource: (id: string) =>
    request<{ message: string }>(`/sources/${id}`, { method: "DELETE" }),

  // Document Imports
  listImports: (params?: { project_id?: string; status?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.project_id) q.set("project_id", params.project_id);
    if (params?.status) q.set("status", params.status);
    if (params?.search) q.set("search", params.search);
    const qs = q.toString();
    return request<ImportedDocument[]>(`/imports${qs ? `?${qs}` : ""}`);
  },
  uploadDocument: (formData: FormData) =>
    request<ImportedDocument>("/imports/upload", {
      method: "POST",
      body: formData,
    }),
  retryImport: (id: string) =>
    request<ImportedDocument>(`/imports/${id}/retry`, { method: "POST" }),
  importDownloadUrl: (id: string) => `${API_BASE}/imports/${id}/download`,

  // Datasets
  listDatasets: (params?: { project_id?: string; search?: string }) => {
    const q = new URLSearchParams();
    if (params?.project_id) q.set("project_id", params.project_id);
    if (params?.search) q.set("search", params.search);
    const qs = q.toString();
    return request<ImportedDataset[]>(`/datasets${qs ? `?${qs}` : ""}`);
  },
  uploadDataset: (formData: FormData) =>
    request<ImportedDataset>("/datasets/upload", {
      method: "POST",
      body: formData,
    }),
  previewDataset: (id: string, limit = 25) =>
    request<DatasetPreview>(`/datasets/${id}/preview?limit=${limit}`),

  // Evidence Registry
  listEvidence: (params?: {
    project_id?: string;
    evidence_type?: string;
    verification_status?: string;
    search?: string;
  }) => {
    const q = new URLSearchParams();
    if (params?.project_id) q.set("project_id", params.project_id);
    if (params?.evidence_type) q.set("evidence_type", params.evidence_type);
    if (params?.verification_status) q.set("verification_status", params.verification_status);
    if (params?.search) q.set("search", params.search);
    const qs = q.toString();
    return request<EvidenceRecord[]>(`/evidence${qs ? `?${qs}` : ""}`);
  },
  createEvidence: (input: Record<string, unknown>) =>
    request<EvidenceRecord>("/evidence", {
      method: "POST",
      body: JSON.stringify(input),
    }),
  updateEvidence: (id: string, patch: Record<string, unknown>) =>
    request<EvidenceRecord>(`/evidence/${id}`, {
      method: "PATCH",
      body: JSON.stringify(patch),
    }),
  deleteEvidence: (id: string) =>
    request<{ message: string }>(`/evidence/${id}`, { method: "DELETE" }),
  approveEvidence: (id: string) =>
    request<EvidenceRecord>(`/evidence/${id}/approve`, { method: "POST" }),
  rejectEvidence: (id: string) =>
    request<EvidenceRecord>(`/evidence/${id}/reject`, { method: "POST" }),

  // Research Agent Runs
  aiStatus: () => request<AIProviderStatus>("/research-runs/ai-status"),
  listResearchRuns: (projectId?: string) => {
    const qs = projectId ? `?project_id=${projectId}` : "";
    return request<ResearchRun[]>(`/research-runs${qs}`);
  },
  startResearchRun: (input: {
    project_id: string;
    enable_web_search?: boolean;
    rss_feed_urls?: string[];
    max_results_per_query?: number;
  }) =>
    request<ResearchRun>("/research-runs", {
      method: "POST",
      body: JSON.stringify(input),
    }),
  getResearchRunSources: (runId: string) =>
    request<ResearchRunSource[]>(`/research-runs/${runId}/sources`),
  getResearchRunErrors: (runId: string) =>
    request<ResearchRunError[]>(`/research-runs/${runId}/errors`),
};
