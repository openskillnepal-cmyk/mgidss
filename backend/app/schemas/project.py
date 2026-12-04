from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, model_validator

ProjectStatus = Literal[
    "Draft",
    "Ready for Research",
    "Researching",
    "Data Review",
    "Analysis",
    "Awaiting Approval",
    "Publication Draft",
    "Completed",
    "Archived",
]

GeographyLinkRole = Literal["primary", "comparison", "secondary"]


class ProjectGeographyInput(BaseModel):
    geographic_entity_id: UUID
    role: GeographyLinkRole = "primary"


class ProjectGeographyResponse(BaseModel):
    id: UUID
    project_id: UUID
    geographic_entity_id: UUID
    role: str
    entity_name: str | None = None
    entity_type: str | None = None
    country_code: str | None = None
    created_at: datetime


class ObjectiveCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    description: str | None = None
    priority: int = Field(default=1, ge=1, le=10)


class ObjectiveUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    description: str | None = None
    priority: int | None = Field(default=None, ge=1, le=10)


class ObjectiveResponse(BaseModel):
    id: UUID
    project_id: UUID
    title: str
    description: str | None = None
    priority: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class QuestionCreate(BaseModel):
    question_text: str = Field(min_length=3)
    topic: str | None = Field(default=None, max_length=150)
    priority: int = Field(default=1, ge=1, le=10)
    status: str = Field(default="Open", max_length=40)


class QuestionUpdate(BaseModel):
    question_text: str | None = Field(default=None, min_length=3)
    topic: str | None = Field(default=None, max_length=150)
    priority: int | None = Field(default=None, ge=1, le=10)
    status: str | None = Field(default=None, max_length=40)


class QuestionResponse(BaseModel):
    id: UUID
    project_id: UUID
    question_text: str
    topic: str | None = None
    priority: int
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TopicCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    description: str | None = None


class TopicResponse(BaseModel):
    id: UUID
    project_id: UUID
    name: str
    description: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ResearchProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=300)
    description: str | None = None
    status: ProjectStatus = "Draft"
    research_date: date | None = None
    evidence_period_start: date | None = None
    evidence_period_end: date | None = None
    is_custom_evidence_period: bool = False
    research_methodology: str | None = None
    target_audience: str | None = Field(default=None, max_length=255)
    intended_publication_type: str | None = Field(default=None, max_length=120)
    is_comparative: bool = False
    geographies: list[ProjectGeographyInput] = Field(default_factory=list)
    objectives: list[ObjectiveCreate] = Field(default_factory=list)
    questions: list[QuestionCreate] = Field(default_factory=list)
    topics: list[TopicCreate] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_evidence_period(self) -> "ResearchProjectCreate":
        if (
            self.evidence_period_start is not None
            and self.evidence_period_end is not None
            and self.evidence_period_start > self.evidence_period_end
        ):
            raise ValueError("evidence_period_start must be on or before evidence_period_end.")
        return self


class ResearchProjectUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    description: str | None = None
    status: ProjectStatus | None = None
    research_date: date | None = None
    evidence_period_start: date | None = None
    evidence_period_end: date | None = None
    is_custom_evidence_period: bool | None = None
    research_methodology: str | None = None
    target_audience: str | None = Field(default=None, max_length=255)
    intended_publication_type: str | None = Field(default=None, max_length=120)
    is_comparative: bool | None = None

    @model_validator(mode="after")
    def validate_evidence_period(self) -> "ResearchProjectUpdate":
        if (
            self.evidence_period_start is not None
            and self.evidence_period_end is not None
            and self.evidence_period_start > self.evidence_period_end
        ):
            raise ValueError("evidence_period_start must be on or before evidence_period_end.")
        return self


class ResearchProjectSummary(BaseModel):
    id: UUID
    title: str
    description: str | None = None
    status: str
    research_date: date
    evidence_period_start: date
    evidence_period_end: date
    is_custom_evidence_period: bool
    research_methodology: str | None = None
    target_audience: str | None = None
    intended_publication_type: str | None = None
    is_comparative: bool
    created_by: UUID | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ResearchProjectDetail(ResearchProjectSummary):
    geographies: list[ProjectGeographyResponse] = Field(default_factory=list)
    objectives: list[ObjectiveResponse] = Field(default_factory=list)
    questions: list[QuestionResponse] = Field(default_factory=list)
    topics: list[TopicResponse] = Field(default_factory=list)
    imported_documents_count: int = 0
    evidence_records_count: int = 0
