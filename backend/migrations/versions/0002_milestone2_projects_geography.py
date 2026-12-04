"""Milestone 2: Geography hierarchy, PostGIS boundaries, and Research Project Management tables.

Revision ID: 0002_m2_projects_geography
Revises: 0001_initial_foundation
Create Date: 2026-12-04
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0002_m2_projects_geography"
down_revision: Union[str, None] = "0001_initial_foundation"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "geographic_entities",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("entity_type", sa.String(length=64), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=True),
        sa.Column("country_code", sa.String(length=16), nullable=True),
        sa.Column("admin_level", sa.Integer(), nullable=True),
        sa.Column("parent_id", sa.Uuid(), nullable=True),
        sa.Column("is_custom", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["parent_id"], ["geographic_entities.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_geographic_entities_name", "geographic_entities", ["name"], unique=False)
    op.create_index("ix_geographic_entities_entity_type", "geographic_entities", ["entity_type"], unique=False)
    op.create_index("ix_geographic_entities_code", "geographic_entities", ["code"], unique=False)
    op.create_index("ix_geographic_entities_country_code", "geographic_entities", ["country_code"], unique=False)
    op.create_index("ix_geographic_entities_admin_level", "geographic_entities", ["admin_level"], unique=False)
    op.create_index("ix_geographic_entities_parent_id", "geographic_entities", ["parent_id"], unique=False)

    op.create_table(
        "geographic_boundaries",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("geographic_entity_id", sa.Uuid(), nullable=False),
        sa.Column("boundary_geojson", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("centroid_lat", sa.Float(), nullable=True),
        sa.Column("centroid_lon", sa.Float(), nullable=True),
        sa.Column("source_name", sa.String(length=255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["geographic_entity_id"], ["geographic_entities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_geographic_boundaries_entity_id",
        "geographic_boundaries",
        ["geographic_entity_id"],
        unique=False,
    )
    op.execute("ALTER TABLE geographic_boundaries ADD COLUMN geom geometry(Geometry, 4326)")
    op.execute("CREATE INDEX ix_geographic_boundaries_geom ON geographic_boundaries USING GIST (geom)")

    op.create_table(
        "geographic_relationships",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("parent_entity_id", sa.Uuid(), nullable=False),
        sa.Column("child_entity_id", sa.Uuid(), nullable=False),
        sa.Column("relationship_type", sa.String(length=64), nullable=False, server_default="contains"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["parent_entity_id"], ["geographic_entities.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["child_entity_id"], ["geographic_entities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "parent_entity_id", "child_entity_id", "relationship_type", name="uq_geo_rel_pair_type"
        ),
    )
    op.create_index(
        "ix_geographic_relationships_parent_entity_id",
        "geographic_relationships",
        ["parent_entity_id"],
        unique=False,
    )
    op.create_index(
        "ix_geographic_relationships_child_entity_id",
        "geographic_relationships",
        ["child_entity_id"],
        unique=False,
    )

    # Expand research_projects with Milestone 2 scope & 12-month evidence period fields
    op.add_column(
        "research_projects",
        sa.Column("research_date", sa.Date(), nullable=False, server_default=sa.text("CURRENT_DATE")),
    )
    op.add_column(
        "research_projects",
        sa.Column(
            "evidence_period_start",
            sa.Date(),
            nullable=False,
            server_default=sa.text("(CURRENT_DATE - INTERVAL '12 months')::date"),
        ),
    )
    op.add_column(
        "research_projects",
        sa.Column(
            "evidence_period_end",
            sa.Date(),
            nullable=False,
            server_default=sa.text("CURRENT_DATE"),
        ),
    )
    op.add_column(
        "research_projects",
        sa.Column("is_custom_evidence_period", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.add_column("research_projects", sa.Column("research_methodology", sa.Text(), nullable=True))
    op.add_column("research_projects", sa.Column("target_audience", sa.String(length=255), nullable=True))
    op.add_column("research_projects", sa.Column("intended_publication_type", sa.String(length=120), nullable=True))
    op.add_column(
        "research_projects",
        sa.Column("is_comparative", sa.Boolean(), nullable=False, server_default=sa.text("false")),
    )
    op.create_index("ix_research_projects_research_date", "research_projects", ["research_date"], unique=False)

    op.create_table(
        "research_project_geographies",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("geographic_entity_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.String(length=32), nullable=False, server_default="primary"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["research_projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["geographic_entity_id"], ["geographic_entities.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "geographic_entity_id", name="uq_project_geography"),
    )
    op.create_index(
        "ix_research_project_geographies_project_id",
        "research_project_geographies",
        ["project_id"],
        unique=False,
    )
    op.create_index(
        "ix_research_project_geographies_entity_id",
        "research_project_geographies",
        ["geographic_entity_id"],
        unique=False,
    )

    op.create_table(
        "research_objectives",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.String(length=300), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["research_projects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_research_objectives_project_id", "research_objectives", ["project_id"], unique=False)

    op.create_table(
        "research_questions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("question_text", sa.Text(), nullable=False),
        sa.Column("topic", sa.String(length=150), nullable=True),
        sa.Column("priority", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("status", sa.String(length=40), nullable=False, server_default="Open"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["research_projects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_research_questions_project_id", "research_questions", ["project_id"], unique=False)

    op.create_table(
        "research_topics",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("name", sa.String(length=200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["research_projects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_research_topics_project_id", "research_topics", ["project_id"], unique=False)


def downgrade() -> None:
    op.drop_table("research_topics")
    op.drop_table("research_questions")
    op.drop_table("research_objectives")
    op.drop_table("research_project_geographies")
    op.drop_index("ix_research_projects_research_date", table_name="research_projects")
    op.drop_column("research_projects", "is_comparative")
    op.drop_column("research_projects", "intended_publication_type")
    op.drop_column("research_projects", "target_audience")
    op.drop_column("research_projects", "research_methodology")
    op.drop_column("research_projects", "is_custom_evidence_period")
    op.drop_column("research_projects", "evidence_period_end")
    op.drop_column("research_projects", "evidence_period_start")
    op.drop_column("research_projects", "research_date")
    op.drop_table("geographic_relationships")
    op.drop_table("geographic_boundaries")
    op.drop_table("geographic_entities")
