from datetime import date, datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

SourceType = Literal[
    "official_government",
    "municipal_record",
    "statistics",
    "institutional_database",
    "academic",
    "media",
    "public_dataset",
    "manual",
]

PermissionStatus = Literal["Permitted", "Restricted", "Pending Review", "Prohibited"]
SourceVerificationStatus = Literal["Unverified", "Verified", "Disputed", "Incomplete Metadata"]

EvidenceType = Literal[
    "Verified fact",
    "Officially reported statistic",
    "Institutional statement",
    "Media report",
    "Citizen perception",
    "Survey result",
    "Analytical observation",
    "Unverified claim",
    "Hypothesis",
    "Historical evidence",
]

ConfidenceLevel = Literal["High", "Moderate", "Low", "Insufficient evidence"]
EvidenceVerificationStatus = Literal["Unverified", "Verified", "Disputed", "Rejected"]


class DataSourceCreate(BaseModel):
    name: str = Field(min_length=1, max_length=300)
    publisher: str | None = Field(default=None, max_length=255)
    source_type: SourceType
    description: str | None = None
    source_url: str | None = None
    document_reference: str | None = Field(default=None, max_length=300)
    geographic_entity_id: UUID | None = None
    geographic_coverage_text: str | None = Field(default=None, max_length=255)
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    last_updated_date: date | None = None
    access_date: date | None = None
    collection_date: date | None = None
    license_name: str | None = Field(default=None, max_length=150)
    permission_status: PermissionStatus = "Pending Review"
    usage_restrictions: str | None = None
    permits_analysis: bool = True
    permits_storage: bool = True
    permits_quotation: bool = False
    permits_redistribution: bool = False
    verification_status: SourceVerificationStatus = "Unverified"
    credibility_notes: str | None = None
    project_ids: list[UUID] = Field(default_factory=list)


class DataSourceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=300)
    publisher: str | None = Field(default=None, max_length=255)
    source_type: SourceType | None = None
    description: str | None = None
    source_url: str | None = None
    document_reference: str | None = Field(default=None, max_length=300)
    geographic_entity_id: UUID | None = None
    geographic_coverage_text: str | None = Field(default=None, max_length=255)
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    last_updated_date: date | None = None
    access_date: date | None = None
    collection_date: date | None = None
    license_name: str | None = Field(default=None, max_length=150)
    permission_status: PermissionStatus | None = None
    usage_restrictions: str | None = None
    permits_analysis: bool | None = None
    permits_storage: bool | None = None
    permits_quotation: bool | None = None
    permits_redistribution: bool | None = None
    verification_status: SourceVerificationStatus | None = None
    credibility_notes: str | None = None


class DataSourceResponse(BaseModel):
    id: UUID
    name: str
    publisher: str | None = None
    source_type: str
    description: str | None = None
    source_url: str | None = None
    document_reference: str | None = None
    geographic_entity_id: UUID | None = None
    geographic_coverage_text: str | None = None
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    last_updated_date: date | None = None
    access_date: date | None = None
    collection_date: date | None = None
    license_name: str | None = None
    permission_status: str
    usage_restrictions: str | None = None
    permits_analysis: bool
    permits_storage: bool
    permits_quotation: bool
    permits_redistribution: bool
    verification_status: str
    credibility_notes: str | None = None
    project_ids: list[UUID] = Field(default_factory=list)
    metadata_warnings: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class ImportedDocumentResponse(BaseModel):
    id: UUID
    project_id: UUID | None = None
    source_id: UUID | None = None
    filename: str
    file_type: str
    file_size_bytes: int
    file_hash: str | None = None
    is_duplicate: bool
    duplicate_of_id: UUID | None = None
    status: str
    extracted_text: str | None = None
    metadata_json: dict | None = None
    error_message: str | None = None
    processed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DatasetColumnInfo(BaseModel):
    name: str
    dtype: str


class DatasetValidationError(BaseModel):
    row_index: int
    error: str
    raw_data: dict | None = None


class ImportedDatasetResponse(BaseModel):
    id: UUID
    project_id: UUID | None = None
    source_id: UUID | None = None
    name: str
    description: str | None = None
    file_type: str
    file_hash: str
    file_size_bytes: int
    row_count: int
    valid_row_count: int
    rejected_row_count: int
    skipped_row_count: int
    columns_json: list | None = None
    validation_errors_json: list | None = None
    geographic_coverage_text: str | None = None
    temporal_coverage_start: date | None = None
    temporal_coverage_end: date | None = None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DatasetRecordResponse(BaseModel):
    id: UUID
    dataset_id: UUID
    row_index: int
    raw_data: dict
    normalized_data: dict | None = None
    row_hash: str
    is_valid: bool
    validation_error: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class DatasetPreviewResponse(BaseModel):
    dataset: ImportedDatasetResponse
    preview_rows: list[DatasetRecordResponse]


class EvidenceCreate(BaseModel):
    project_id: UUID
    source_id: UUID | None = None
    document_id: UUID | None = None
    dataset_id: UUID | None = None
    title: str = Field(min_length=1, max_length=300)
    description: str | None = None
    evidence_type: EvidenceType
    extracted_content: str = Field(min_length=1)
    supporting_reference: str | None = None
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    collection_method: str = Field(default="Manual Entry", max_length=80)
    confidence_level: ConfidenceLevel = "Moderate"
    confidence_justification: str | None = None
    limitations_notes: str | None = None
    geographic_entity_ids: list[UUID] = Field(default_factory=list)


class EvidenceUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=300)
    description: str | None = None
    evidence_type: EvidenceType | None = None
    extracted_content: str | None = Field(default=None, min_length=1)
    supporting_reference: str | None = None
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    verification_status: EvidenceVerificationStatus | None = None
    review_status: Literal["Pending", "Approved", "Rejected"] | None = None
    confidence_level: ConfidenceLevel | None = None
    confidence_justification: str | None = None
    limitations_notes: str | None = None


class EvidenceResponse(BaseModel):
    id: UUID
    project_id: UUID | None = None
    source_id: UUID | None = None
    document_id: UUID | None = None
    dataset_id: UUID | None = None
    title: str
    description: str | None = None
    evidence_type: str
    extracted_content: str
    supporting_reference: str | None = None
    publication_date: date | None = None
    data_period_start: date | None = None
    data_period_end: date | None = None
    collection_method: str
    verification_status: str
    review_status: str
    confidence_level: str
    confidence_justification: str | None = None
    limitations_notes: str | None = None
    content_hash: str | None = None
    is_potential_duplicate: bool = False
    geographic_entity_ids: list[UUID] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
