import uuid
from datetime import date, datetime

from sqlalchemy import (
    Boolean,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.identity import JSONVariant, utcnow


class DataSource(Base):
    """Registered data source with provenance, dates, and usage permissions."""

    __tablename__ = "data_sources"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    publisher: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    source_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    document_reference: Mapped[str | None] = mapped_column(String(300), nullable=True)
    geographic_entity_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("geographic_entities.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    geographic_coverage_text: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Separate provenance dates
    publication_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    data_period_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    data_period_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_updated_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    access_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    collection_date: Mapped[date | None] = mapped_column(Date, nullable=True)

    # Rights & licensing (never assume redistribution is allowed)
    license_name: Mapped[str | None] = mapped_column(String(150), nullable=True)
    permission_status: Mapped[str] = mapped_column(String(50), nullable=False, default="Pending Review", index=True)
    usage_restrictions: Mapped[str | None] = mapped_column(Text, nullable=True)
    permits_analysis: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    permits_storage: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    permits_quotation: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    permits_redistribution: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    verification_status: Mapped[str] = mapped_column(String(50), nullable=False, default="Unverified", index=True)
    credibility_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    project_links: Mapped[list["ProjectSource"]] = relationship(
        back_populates="source", cascade="all, delete-orphan"
    )


class ProjectSource(Base):
    """Associates data sources with research projects."""

    __tablename__ = "project_sources"
    __table_args__ = (UniqueConstraint("project_id", "source_id", name="uq_project_source"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("data_sources.id", ondelete="CASCADE"), nullable=False, index=True
    )
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    source: Mapped["DataSource"] = relationship(back_populates="project_links")


class ImportedDataset(Base):
    """Structured dataset upload with detected schema, counts, and validation errors."""

    __tablename__ = "imported_datasets"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("research_projects.id", ondelete="CASCADE"), nullable=True, index=True
    )
    source_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("data_sources.id", ondelete="SET NULL"), nullable=True, index=True
    )
    document_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("imported_documents.id", ondelete="SET NULL"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(300), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_type: Mapped[str] = mapped_column(String(32), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(500), nullable=False)
    file_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    row_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    valid_row_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    rejected_row_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skipped_row_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    columns_json: Mapped[list | None] = mapped_column(JSONVariant, nullable=True)
    validation_errors_json: Mapped[list | None] = mapped_column(JSONVariant, nullable=True)
    geographic_coverage_text: Mapped[str | None] = mapped_column(String(255), nullable=True)
    temporal_coverage_start: Mapped[date | None] = mapped_column(Date, nullable=True)
    temporal_coverage_end: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="Uploaded", index=True)

    created_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    records: Mapped[list["DatasetRecord"]] = relationship(
        back_populates="dataset", cascade="all, delete-orphan"
    )


class DatasetRecord(Base):
    """Individual row imported from a structured dataset."""

    __tablename__ = "dataset_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    dataset_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("imported_datasets.id", ondelete="CASCADE"), nullable=False, index=True
    )
    row_index: Mapped[int] = mapped_column(Integer, nullable=False)
    raw_data: Mapped[dict] = mapped_column(JSONVariant, nullable=False)
    normalized_data: Mapped[dict | None] = mapped_column(JSONVariant, nullable=True)
    row_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    is_valid: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    validation_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    dataset: Mapped["ImportedDataset"] = relationship(back_populates="records")


class EvidenceGeography(Base):
    """Links an evidence record to one or more geographic entities."""

    __tablename__ = "evidence_geographies"
    __table_args__ = (
        UniqueConstraint("evidence_id", "geographic_entity_id", name="uq_evidence_geography"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    evidence_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("evidence_records.id", ondelete="CASCADE"), nullable=False, index=True
    )
    geographic_entity_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("geographic_entities.id", ondelete="CASCADE"), nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
