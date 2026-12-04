import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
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


class GeographicEntity(Base):
    """Extensible hierarchical or custom geographic entity."""

    __tablename__ = "geographic_entities"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    entity_type: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    code: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    country_code: Mapped[str | None] = mapped_column(String(16), nullable=True, index=True)
    admin_level: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)
    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("geographic_entities.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    metadata_json: Mapped[dict | None] = mapped_column(JSONVariant, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    parent: Mapped["GeographicEntity | None"] = relationship(
        remote_side=[id], back_populates="children"
    )
    children: Mapped[list["GeographicEntity"]] = relationship(back_populates="parent")
    boundaries: Mapped[list["GeographicBoundary"]] = relationship(
        back_populates="entity", cascade="all, delete-orphan"
    )


class GeographicBoundary(Base):
    """Geographic boundary stored as GeoJSON (and PostGIS geometry in PostgreSQL)."""

    __tablename__ = "geographic_boundaries"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    geographic_entity_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    boundary_geojson: Mapped[dict] = mapped_column(JSONVariant, nullable=False)
    centroid_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    centroid_lon: Mapped[float | None] = mapped_column(Float, nullable=True)
    source_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    entity: Mapped["GeographicEntity"] = relationship(back_populates="boundaries")


class GeographicRelationship(Base):
    """Explicit non-tree or cross-boundary geographic relationships."""

    __tablename__ = "geographic_relationships"
    __table_args__ = (
        UniqueConstraint(
            "parent_entity_id",
            "child_entity_id",
            "relationship_type",
            name="uq_geo_rel_pair_type",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    parent_entity_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    child_entity_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("geographic_entities.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    relationship_type: Mapped[str] = mapped_column(String(64), nullable=False, default="contains")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
