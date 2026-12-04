from datetime import datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    total_projects: int
    active_projects: int
    completed_projects: int
    awaiting_review_projects: int
    total_imported_documents: int
    total_evidence_records: int
    research_tasks_in_progress: int
    completed_research_reports: int
    published_publications: int
    draft_publications: int
    total_orders: int
    pending_orders: int
    recorded_sales: Decimal


class ActivityItemResponse(BaseModel):
    id: UUID
    user_id: UUID | None = None
    actor_name: str | None = None
    action: str
    resource_type: str
    resource_id: str | None = None
    details: dict | None = None
    created_at: datetime
