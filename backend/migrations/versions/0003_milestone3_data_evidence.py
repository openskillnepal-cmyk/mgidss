"""Milestone 3: Data Sources, Imported Documents, Datasets, and Evidence Management.

Revision ID: 0003_m3_data_evidence
Revises: 0002_m2_projects_geography
Create Date: 2026-12-04
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0003_m3_data_evidence"
down_revision: Union[str, None] = "0002_m2_projects_geography"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "data_sources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=300), nullable=False),
        sa.Column("publisher", sa.String(length=255), nullable=True),
        sa.Column("source_type", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("source_url", sa.Text(), nullable=True),
        sa.Column("document_reference", sa.String(length=300), nullable=True),
        sa.Column("geographic_entity_id", sa.Uuid(), nullable=True),
        sa.Column("geographic_coverage_text", sa.String(length=255), nullable=True),
        sa.Column("publication_date", sa.Date(), nullable=True),
        sa.Column("data_period_start", sa.Date(), nullable=True),
        sa.Column("data_period_end", sa.Date(), nullable=True),
        sa.Column("last_updated_date", sa.Date(), nullable=True),
        sa.Column("access_date", sa.Date(), nullable=True),
        sa.Column("collection_date", sa.Date(), nullable=True),
        sa.Column("license_name", sa.String(length=150), nullable=True),
        sa.Column("permission_status", sa.String(length=50), nullable=False, server_default="Pending Review"),
        sa.Column("usage_restrictions", sa.Text(), nullable=True),
        sa.Column("permits_analysis", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("permits_storage", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("permits_quotation", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("permits_redistribution", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("verification_status", sa.String(length=50), nullable=False, server_default="Unverified"),
        sa.Column("credibility_notes", sa.Text(), nullable=True),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["geographic_entity_id"], ["geographic_entities.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_data_sources_name", "data_sources", ["name"], unique=False)
    op.create_index("ix_data_sources_source_type", "data_sources", ["source_type"], unique=False)
    op.create_index("ix_data_sources_geographic_entity_id", "data_sources", ["geographic_entity_id"], unique=False)
    op.create_index("ix_data_sources_publication_date", "data_sources", ["publication_date"], unique=False)
    op.create_index("ix_data_sources_permission_status", "data_sources", ["permission_status"], unique=False)
    op.create_index("ix_data_sources_verification_status", "data_sources", ["verification_status"], unique=False)

    op.create_table(
        "project_sources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["research_projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "source_id", name="uq_project_source"),
    )
    op.create_index("ix_project_sources_project_id", "project_sources", ["project_id"], unique=False)
    op.create_index("ix_project_sources_source_id", "project_sources", ["source_id"], unique=False)

    # Expand imported_documents
    op.add_column("imported_documents", sa.Column("source_id", sa.Uuid(), nullable=True))
    op.add_column("imported_documents", sa.Column("storage_key", sa.String(length=500), nullable=True))
    op.add_column("imported_documents", sa.Column("file_size_bytes", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("imported_documents", sa.Column("file_hash", sa.String(length=64), nullable=True))
    op.add_column(
        "imported_documents",
        sa.Column("is_duplicate", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column("imported_documents", sa.Column("duplicate_of_id", sa.Uuid(), nullable=True))
    op.add_column("imported_documents", sa.Column("extracted_text", sa.Text(), nullable=True))
    op.add_column(
        "imported_documents",
        sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column("imported_documents", sa.Column("error_message", sa.Text(), nullable=True))
    op.add_column("imported_documents", sa.Column("uploaded_by", sa.Uuid(), nullable=True))
    op.add_column("imported_documents", sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "imported_documents",
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_foreign_key(
        "fk_imported_documents_source_id", "imported_documents", "data_sources", ["source_id"], ["id"], ondelete="SET NULL"
    )
    op.create_foreign_key(
        "fk_imported_documents_duplicate_of_id",
        "imported_documents",
        "imported_documents",
        ["duplicate_of_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_imported_documents_uploaded_by", "imported_documents", "users", ["uploaded_by"], ["id"], ondelete="SET NULL"
    )
    op.create_index("ix_imported_documents_source_id", "imported_documents", ["source_id"], unique=False)
    op.create_index("ix_imported_documents_file_hash", "imported_documents", ["file_hash"], unique=False)

    op.create_table(
        "imported_datasets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=True),
        sa.Column("source_id", sa.Uuid(), nullable=True),
        sa.Column("document_id", sa.Uuid(), nullable=True),
        sa.Column("name", sa.String(length=300), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("file_type", sa.String(length=32), nullable=False),
        sa.Column("storage_key", sa.String(length=500), nullable=False),
        sa.Column("file_hash", sa.String(length=64), nullable=False),
        sa.Column("file_size_bytes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("valid_row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("rejected_row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("skipped_row_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("columns_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("validation_errors_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("geographic_coverage_text", sa.String(length=255), nullable=True),
        sa.Column("temporal_coverage_start", sa.Date(), nullable=True),
        sa.Column("temporal_coverage_end", sa.Date(), nullable=True),
        sa.Column("status", sa.String(length=50), nullable=False, server_default="Uploaded"),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["research_projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["document_id"], ["imported_documents.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_imported_datasets_project_id", "imported_datasets", ["project_id"], unique=False)
    op.create_index("ix_imported_datasets_source_id", "imported_datasets", ["source_id"], unique=False)
    op.create_index("ix_imported_datasets_file_hash", "imported_datasets", ["file_hash"], unique=False)
    op.create_index("ix_imported_datasets_status", "imported_datasets", ["status"], unique=False)

    op.create_table(
        "dataset_records",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("dataset_id", sa.Uuid(), nullable=False),
        sa.Column("row_index", sa.Integer(), nullable=False),
        sa.Column("raw_data", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("normalized_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("row_hash", sa.String(length=64), nullable=False),
        sa.Column("is_valid", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("validation_error", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["dataset_id"], ["imported_datasets.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_dataset_records_dataset_id", "dataset_records", ["dataset_id"], unique=False)
    op.create_index("ix_dataset_records_row_hash", "dataset_records", ["row_hash"], unique=False)

    # Expand evidence_records
    op.add_column("evidence_records", sa.Column("source_id", sa.Uuid(), nullable=True))
    op.add_column("evidence_records", sa.Column("document_id", sa.Uuid(), nullable=True))
    op.add_column("evidence_records", sa.Column("dataset_id", sa.Uuid(), nullable=True))
    op.add_column(
        "evidence_records",
        sa.Column("title", sa.String(length=300), nullable=False, server_default="Untitled Evidence"),
    )
    op.add_column("evidence_records", sa.Column("description", sa.Text(), nullable=True))
    op.add_column(
        "evidence_records",
        sa.Column("extracted_content", sa.Text(), nullable=False, server_default=""),
    )
    op.add_column("evidence_records", sa.Column("supporting_reference", sa.Text(), nullable=True))
    op.add_column("evidence_records", sa.Column("publication_date", sa.Date(), nullable=True))
    op.add_column("evidence_records", sa.Column("data_period_start", sa.Date(), nullable=True))
    op.add_column("evidence_records", sa.Column("data_period_end", sa.Date(), nullable=True))
    op.add_column(
        "evidence_records",
        sa.Column("collection_method", sa.String(length=80), nullable=False, server_default="Manual Entry"),
    )
    op.add_column(
        "evidence_records",
        sa.Column("verification_status", sa.String(length=50), nullable=False, server_default="Unverified"),
    )
    op.add_column(
        "evidence_records",
        sa.Column("confidence_level", sa.String(length=50), nullable=False, server_default="Moderate"),
    )
    op.add_column("evidence_records", sa.Column("confidence_justification", sa.Text(), nullable=True))
    op.add_column("evidence_records", sa.Column("limitations_notes", sa.Text(), nullable=True))
    op.add_column("evidence_records", sa.Column("content_hash", sa.String(length=64), nullable=True))
    op.add_column("evidence_records", sa.Column("created_by", sa.Uuid(), nullable=True))
    op.add_column(
        "evidence_records",
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_foreign_key(
        "fk_evidence_records_source_id", "evidence_records", "data_sources", ["source_id"], ["id"], ondelete="SET NULL"
    )
    op.create_foreign_key(
        "fk_evidence_records_document_id",
        "evidence_records",
        "imported_documents",
        ["document_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_evidence_records_dataset_id",
        "evidence_records",
        "imported_datasets",
        ["dataset_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_foreign_key(
        "fk_evidence_records_created_by", "evidence_records", "users", ["created_by"], ["id"], ondelete="SET NULL"
    )
    op.create_index("ix_evidence_records_source_id", "evidence_records", ["source_id"], unique=False)
    op.create_index("ix_evidence_records_document_id", "evidence_records", ["document_id"], unique=False)
    op.create_index("ix_evidence_records_dataset_id", "evidence_records", ["dataset_id"], unique=False)
    op.create_index("ix_evidence_records_evidence_type", "evidence_records", ["evidence_type"], unique=False)
    op.create_index("ix_evidence_records_verification_status", "evidence_records", ["verification_status"], unique=False)
    op.create_index("ix_evidence_records_content_hash", "evidence_records", ["content_hash"], unique=False)

    op.create_table(
        "evidence_geographies",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("evidence_id", sa.Uuid(), nullable=False),
        sa.Column("geographic_entity_id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["evidence_id"], ["evidence_records.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["geographic_entity_id"], ["geographic_entities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("evidence_id", "geographic_entity_id", name="uq_evidence_geography"),
    )
    op.create_index("ix_evidence_geographies_evidence_id", "evidence_geographies", ["evidence_id"], unique=False)
    op.create_index(
        "ix_evidence_geographies_geographic_entity_id",
        "evidence_geographies",
        ["geographic_entity_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_table("evidence_geographies")
    for idx in [
        "ix_evidence_records_content_hash",
        "ix_evidence_records_verification_status",
        "ix_evidence_records_evidence_type",
        "ix_evidence_records_dataset_id",
        "ix_evidence_records_document_id",
        "ix_evidence_records_source_id",
    ]:
        op.drop_index(idx, table_name="evidence_records")
    for fk in [
        "fk_evidence_records_created_by",
        "fk_evidence_records_dataset_id",
        "fk_evidence_records_document_id",
        "fk_evidence_records_source_id",
    ]:
        op.drop_constraint(fk, "evidence_records", type_="foreignkey")
    for col in [
        "updated_at",
        "created_by",
        "content_hash",
        "limitations_notes",
        "confidence_justification",
        "confidence_level",
        "verification_status",
        "collection_method",
        "data_period_end",
        "data_period_start",
        "publication_date",
        "supporting_reference",
        "extracted_content",
        "description",
        "title",
        "dataset_id",
        "document_id",
        "source_id",
    ]:
        op.drop_column("evidence_records", col)

    op.drop_table("dataset_records")
    op.drop_table("imported_datasets")

    op.drop_index("ix_imported_documents_file_hash", table_name="imported_documents")
    op.drop_index("ix_imported_documents_source_id", table_name="imported_documents")
    op.drop_constraint("fk_imported_documents_uploaded_by", "imported_documents", type_="foreignkey")
    op.drop_constraint("fk_imported_documents_duplicate_of_id", "imported_documents", type_="foreignkey")
    op.drop_constraint("fk_imported_documents_source_id", "imported_documents", type_="foreignkey")
    for col in [
        "updated_at",
        "processed_at",
        "uploaded_by",
        "error_message",
        "metadata_json",
        "extracted_text",
        "duplicate_of_id",
        "is_duplicate",
        "file_hash",
        "file_size_bytes",
        "storage_key",
        "source_id",
    ]:
        op.drop_column("imported_documents", col)

    op.drop_table("project_sources")
    op.drop_table("data_sources")
