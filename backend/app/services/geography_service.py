import json
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.models import AuditLog, GeographicBoundary, GeographicEntity, GeographicRelationship, User
from app.schemas.geography import (
    GeographicBoundaryCreate,
    GeographicEntityCreate,
    GeographicEntityUpdate,
    GeographicRelationshipCreate,
)

ADMIN_LEVEL_DEFAULTS = {
    "country": 1,
    "province_state": 2,
    "district": 3,
    "municipality_city": 4,
    "ward": 5,
    "neighborhood": 6,
    "custom_area": 0,
}


def list_geographies(
    db: Session,
    entity_type: str | None = None,
    country_code: str | None = None,
    parent_id: UUID | None = None,
    search: str | None = None,
) -> list[GeographicEntity]:
    stmt = select(GeographicEntity)
    if entity_type:
        stmt = stmt.where(GeographicEntity.entity_type == entity_type)
    if country_code:
        stmt = stmt.where(GeographicEntity.country_code == country_code.upper())
    if parent_id:
        stmt = stmt.where(GeographicEntity.parent_id == parent_id)
    if search:
        stmt = stmt.where(GeographicEntity.name.ilike(f"%{search.strip()}%"))
    stmt = stmt.order_by(GeographicEntity.admin_level.asc().nullslast(), GeographicEntity.name.asc())
    return list(db.scalars(stmt).all())


def get_geography_or_404(db: Session, geography_id: UUID) -> GeographicEntity:
    entity = db.scalar(select(GeographicEntity).where(GeographicEntity.id == geography_id))
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Geographic entity not found.",
        )
    return entity


def create_geography(
    db: Session,
    payload: GeographicEntityCreate,
    user: User,
) -> GeographicEntity:
    if payload.parent_id is not None:
        get_geography_or_404(db, payload.parent_id)

    admin_level = (
        payload.admin_level
        if payload.admin_level is not None
        else ADMIN_LEVEL_DEFAULTS.get(payload.entity_type, 0)
    )
    is_custom = payload.is_custom or payload.entity_type == "custom_area"

    entity = GeographicEntity(
        name=payload.name.strip(),
        entity_type=payload.entity_type,
        code=payload.code.strip() if payload.code else None,
        country_code=payload.country_code.strip().upper() if payload.country_code else None,
        admin_level=admin_level,
        parent_id=payload.parent_id,
        is_custom=is_custom,
        description=payload.description,
        metadata_json=payload.metadata_json,
    )
    db.add(entity)
    db.flush()

    if payload.parent_id is not None:
        db.add(
            GeographicRelationship(
                parent_entity_id=payload.parent_id,
                child_entity_id=entity.id,
                relationship_type="contains",
            )
        )

    db.add(
        AuditLog(
            user_id=user.id,
            action="geography.created",
            resource_type="geographic_entity",
            resource_id=str(entity.id),
            details={"name": entity.name, "entity_type": entity.entity_type},
        )
    )
    db.commit()
    db.refresh(entity)
    return entity


def update_geography(
    db: Session,
    geography_id: UUID,
    payload: GeographicEntityUpdate,
    user: User,
) -> GeographicEntity:
    entity = get_geography_or_404(db, geography_id)
    data = payload.model_dump(exclude_unset=True)
    if "parent_id" in data and data["parent_id"] is not None:
        if data["parent_id"] == entity.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A geographic entity cannot be its own parent.",
            )
        get_geography_or_404(db, data["parent_id"])

    if "country_code" in data and data["country_code"]:
        data["country_code"] = data["country_code"].strip().upper()

    for key, value in data.items():
        setattr(entity, key, value)

    db.add(
        AuditLog(
            user_id=user.id,
            action="geography.updated",
            resource_type="geographic_entity",
            resource_id=str(entity.id),
            details={"updated_fields": list(data.keys())},
        )
    )
    db.commit()
    db.refresh(entity)
    return entity


def get_geography_children(db: Session, geography_id: UUID) -> list[GeographicEntity]:
    get_geography_or_404(db, geography_id)
    return list(
        db.scalars(
            select(GeographicEntity)
            .where(GeographicEntity.parent_id == geography_id)
            .order_by(GeographicEntity.name.asc())
        ).all()
    )


def add_geography_boundary(
    db: Session,
    geography_id: UUID,
    payload: GeographicBoundaryCreate,
    user: User,
) -> GeographicBoundary:
    get_geography_or_404(db, geography_id)
    if "type" not in payload.boundary_geojson:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="boundary_geojson must be a valid GeoJSON object with a 'type' field.",
        )

    boundary = GeographicBoundary(
        geographic_entity_id=geography_id,
        boundary_geojson=payload.boundary_geojson,
        centroid_lat=payload.centroid_lat,
        centroid_lon=payload.centroid_lon,
        source_name=payload.source_name,
    )
    db.add(boundary)
    db.flush()

    # Populate PostGIS geometry column when running on PostgreSQL
    if db.bind and db.bind.dialect.name == "postgresql":
        geojson_str = json.dumps(payload.boundary_geojson)
        db.execute(
            text(
                "UPDATE geographic_boundaries "
                "SET geom = ST_SetSRID(ST_GeomFromGeoJSON(:geojson), 4326) "
                "WHERE id = :bid"
            ),
            {"geojson": geojson_str, "bid": str(boundary.id)},
        )

    db.add(
        AuditLog(
            user_id=user.id,
            action="geography.boundary_added",
            resource_type="geographic_entity",
            resource_id=str(geography_id),
            details={"boundary_id": str(boundary.id)},
        )
    )
    db.commit()
    db.refresh(boundary)
    return boundary


def list_geography_boundaries(db: Session, geography_id: UUID) -> list[GeographicBoundary]:
    get_geography_or_404(db, geography_id)
    return list(
        db.scalars(
            select(GeographicBoundary)
            .where(GeographicBoundary.geographic_entity_id == geography_id)
            .order_by(GeographicBoundary.created_at.desc())
        ).all()
    )


def create_geography_relationship(
    db: Session,
    payload: GeographicRelationshipCreate,
    user: User,
) -> GeographicRelationship:
    if payload.parent_entity_id == payload.child_entity_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Parent and child geographic entities must be different.",
        )
    get_geography_or_404(db, payload.parent_entity_id)
    get_geography_or_404(db, payload.child_entity_id)

    rel = GeographicRelationship(
        parent_entity_id=payload.parent_entity_id,
        child_entity_id=payload.child_entity_id,
        relationship_type=payload.relationship_type,
    )
    db.add(rel)
    db.flush()
    db.add(
        AuditLog(
            user_id=user.id,
            action="geography.relationship_created",
            resource_type="geographic_relationship",
            resource_id=str(rel.id),
            details={
                "parent_entity_id": str(payload.parent_entity_id),
                "child_entity_id": str(payload.child_entity_id),
                "relationship_type": payload.relationship_type,
            },
        )
    )
    db.commit()
    db.refresh(rel)
    return rel
