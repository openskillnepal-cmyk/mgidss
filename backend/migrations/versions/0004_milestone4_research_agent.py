"""Milestone 4: Current-Data Research Agent runs, sources, errors, and AI execution logs.

Revision ID: 0004_m4_research_agent
Revises: 0003_m3_data_evidence
Create Date: 2026-12-04
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0004_m4_research_agent"
down_revision: Union[str, None] = "0003_m3_data_evidence"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "research_runs",
        sa.Column("execution_date", sa.Date(), nullable=False, server_default=sa.text("CURRENT_DATE")),
    )
    op.add_column("research_runs", sa.Column("preferred_period_start", sa.Date(), nullable=True))
    op.add_column("research_runs", sa.Column("preferred_period_end", sa.Date(), nullable=True))
    op.add_column(
        "research_runs",
        sa.Column("search_plan_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column(
        "research_runs",
        sa.Column("progress_stage", sa.String(length=80), nullable=False, server_default="Initialized"),
    )
    op.add_column(
        "research_runs",
        sa.Column("progress_percent", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "research_runs",
        sa.Column("sources_discovered_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "research_runs",
        sa.Column("sources_in_window_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "research_runs",
        sa.Column("sources_outdated_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "research_runs",
        sa.Column("evidence_extracted_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "research_runs",
        sa.Column("limitations_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
    )
    op.add_column("research_runs", sa.Column("initiated_by", sa.Uuid(), nullable=True))
    op.add_column(
        "research_runs",
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
    )
    op.create_foreign_key(
        "fk_research_runs_initiated_by", "research_runs", "users", ["initiated_by"], ["id"], ondelete="SET NULL"
    )

    op.create_table(
        "research_run_sources",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("run_id", sa.Uuid(), nullable=False),
        sa.Column("source_id", sa.Uuid(), nullable=True),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("url", sa.Text(), nullable=True),
        sa.Column("provider_name", sa.String(length=80), nullable=False),
        sa.Column("source_type", sa.String(length=64), nullable=False, server_default="media"),
        sa.Column("publication_date", sa.Date(), nullable=True),
        sa.Column("data_period_start", sa.Date(), nullable=True),
        sa.Column("data_period_end", sa.Date(), nullable=True),
        sa.Column("in_preferred_window", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_historical_or_outdated", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("is_duplicate", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("geographic_match", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("retrieval_status", sa.String(length=40), nullable=False, server_default="Retrieved"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["research_runs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_id"], ["data_sources.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_research_run_sources_run_id", "research_run_sources", ["run_id"], unique=False)
    op.create_index("ix_research_run_sources_source_id", "research_run_sources", ["source_id"], unique=False)

    op.create_table(
        "research_run_errors",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("run_id", sa.Uuid(), nullable=False),
        sa.Column("stage", sa.String(length=64), nullable=False),
        sa.Column("provider_name", sa.String(length=80), nullable=True),
        sa.Column("target_url", sa.Text(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["research_runs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_research_run_errors_run_id", "research_run_errors", ["run_id"], unique=False)

    op.create_table(
        "ai_providers",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=80), nullable=False),
        sa.Column("provider_type", sa.String(length=64), nullable=False),
        sa.Column("base_url", sa.String(length=300), nullable=True),
        sa.Column("default_model", sa.String(length=120), nullable=True),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_available", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("last_checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    op.create_table(
        "ai_execution_logs",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("run_id", sa.Uuid(), nullable=True),
        sa.Column("project_id", sa.Uuid(), nullable=True),
        sa.Column("provider_name", sa.String(length=80), nullable=False),
        sa.Column("model_name", sa.String(length=120), nullable=False),
        sa.Column("prompt_version", sa.String(length=40), nullable=False, server_default="v1"),
        sa.Column("task_type", sa.String(length=80), nullable=False),
        sa.Column("input_references", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("output_references", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("status", sa.String(length=40), nullable=False, server_default="Succeeded"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["run_id"], ["research_runs.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["project_id"], ["research_projects.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_ai_execution_logs_run_id", "ai_execution_logs", ["run_id"], unique=False)
    op.create_index("ix_ai_execution_logs_project_id", "ai_execution_logs", ["project_id"], unique=False)


def downgrade() -> None:
    op.drop_table("ai_execution_logs")
    op.drop_table("ai_providers")
    op.drop_table("research_run_errors")
    op.drop_table("research_run_sources")
    op.drop_constraint("fk_research_runs_initiated_by", "research_runs", type_="foreignkey")
    for col in [
        "updated_at",
        "initiated_by",
        "limitations_json",
        "evidence_extracted_count",
        "sources_outdated_count",
        "sources_in_window_count",
        "sources_discovered_count",
        "progress_percent",
        "progress_stage",
        "search_plan_json",
        "preferred_period_end",
        "preferred_period_start",
        "execution_date",
    ]:
        op.drop_column("research_runs", col)
