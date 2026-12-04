from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field


class ResearchRunCreate(BaseModel):
    project_id: UUID
    enable_web_search: bool = False
    rss_feed_urls: list[str] = Field(default_factory=list)
    max_results_per_query: int = Field(default=5, ge=1, le=20)


class ResearchRunSourceResponse(BaseModel):
    id: UUID
    run_id: UUID
    source_id: UUID | None = None
    title: str
    url: str | None = None
    provider_name: str
    source_type: str
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    in_preferred_window: bool
    is_historical_or_outdated: bool
    is_duplicate: bool
    geographic_match: bool
    retrieval_status: str
    notes: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ResearchRunErrorResponse(BaseModel):
    id: UUID
    run_id: UUID
    stage: str
    provider_name: str | None = None
    target_url: str | None = None
    error_message: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ResearchRunResponse(BaseModel):
    id: UUID
    project_id: UUID | None = None
    status: str
    execution_date: date
    preferred_period_start: date | None = None
    preferred_period_end: date | None = None
    search_plan_json: dict | None = None
    progress_stage: str
    progress_percent: int
    sources_discovered_count: int
    sources_in_window_count: int
    sources_outdated_count: int
    evidence_extracted_count: int
    limitations_json: list | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class AIProviderStatusResponse(BaseModel):
    configured_provider: str
    ollama_available: bool
    fallback_active: bool
