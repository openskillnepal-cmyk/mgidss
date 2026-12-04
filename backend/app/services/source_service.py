from datetime import date, timedelta
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLog, DataSource, GeographicEntity, ProjectSource, ResearchProject, User
from app.schemas.data_management import DataSourceCreate, DataSourceResponse, DataSourceUpdate


def _compute_metadata_warnings(source: DataSource) -> list[str]:
    warnings: list[str] = []
    if not source.publication_date:
        warnings.append("Missing publication date.")
    else:
        if source.publication_date < (date.today() - timedelta(days=365)):
            warnings.append("Source publication date is older than 12 months.")
    if not source.data_period_start and not source.data_period_end:
        warnings.append("Underlying data collection period not recorded.")
    if not source.license_name and source.permission_status == "Pending Review":
        warnings.append("License and usage permissions pending review.")
    return warnings


def _to_response(db: Session, source: DataSource) -> DataSourceResponse:
    project_ids = list(
        db.scalars(select(ProjectSource.project_id).where(ProjectSource.source_id == source.id)).all()
    )
    return DataSourceResponse(
        id=source.id,
        name=source.name,
        publisher=source.publisher,
        source_type=source.source_type,
        description=source.description,
        source_url=source.source_url,
        document_reference=source.document_reference,
        geographic_entity_id=source.geographic_entity_id,
        geographic_coverage_text=source.geographic_coverage_text,
        publication_date=source.publication_date,
        data_period_start=source.data_period_start,
        data_period_end=source.data_period_end,
        last_updated_date=source.last_updated_date,
        access_date=source.access_date,
        collection_date=source.collection_date,
        license_name=source.license_name,
        permission_status=source.permission_status,
        usage_restrictions=source.usage_restrictions,
        permits_analysis=source.permits_analysis,
        permits_storage=source.permits_storage,
        permits_quotation=source.permits_quotation,
        permits_redistribution=source.permits_redistribution,
        verification_status=source.verification_status,
        credibility_notes=source.credibility_notes,
        project_ids=project_ids,
        metadata_warnings=_compute_metadata_warnings(source),
        created_at=source.created_at,
        updated_at=source.updated_at,
    )


def get_source_or_404(db: Session, source_id: UUID) -> DataSource:
    src = db.scalar(select(DataSource).where(DataSource.id == source_id))
    if not src:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Data source not found.")
    return src


def list_sources(
    db: Session,
    project_id: UUID | None = None,
    source_type: str | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[DataSourceResponse]:
    stmt = select(DataSource)
    if project_id is not None:
        stmt = stmt.join(ProjectSource, ProjectSource.source_id == DataSource.id).where(
            ProjectSource.project_id == project_id
        )
    if source_type:
        stmt = stmt.where(DataSource.source_type == source_type)
    if search:
        stmt = stmt.where(DataSource.name.ilike(f"%{search.strip()}%"))
    stmt = stmt.order_by(DataSource.updated_at.desc()).limit(limit).offset(offset)
    rows = list(db.scalars(stmt).all())
    return [_to_response(db, s) for s in rows]


def create_source(db: Session, payload: DataSourceCreate, user: User) -> DataSourceResponse:
    if payload.geographic_entity_id is not None:
        geo = db.scalar(
            select(GeographicEntity).where(GeographicEntity.id == payload.geographic_entity_id)
        )
        if not geo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Geographic entity not found."
            )

    source = DataSource(
        name=payload.name.strip(),
        publisher=payload.publisher,
        source_type=payload.source_type,
        description=payload.description,
        source_url=payload.source_url,
        document_reference=payload.document_reference,
        geographic_entity_id=payload.geographic_entity_id,
        geographic_coverage_text=payload.geographic_coverage_text,
        publication_date=payload.publication_date,
        data_period_start=payload.data_period_start,
        data_period_end=payload.data_period_end,
        last_updated_date=payload.last_updated_date,
        access_date=payload.access_date,
        collection_date=payload.collection_date,
        license_name=payload.license_name,
        permission_status=payload.permission_status,
        usage_restrictions=payload.usage_restrictions,
        permits_analysis=payload.permits_analysis,
        permits_storage=payload.permits_storage,
        permits_quotation=payload.permits_quotation,
        permits_redistribution=payload.permits_redistribution,
        verification_status=payload.verification_status,
        credibility_notes=payload.credibility_notes,
        created_by=user.id,
    )
    db.add(source)
    db.flush()

    for pid in payload.project_ids:
        proj = db.scalar(select(ResearchProject).where(ResearchProject.id == pid))
        if not proj:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail=f"Project {pid} not found."
            )
        db.add(ProjectSource(project_id=pid, source_id=source.id))

    db.add(
        AuditLog(
            user_id=user.id,
            action="source.created",
            resource_type="data_source",
            resource_id=str(source.id),
            details={"name": source.name, "source_type": source.source_type},
        )
    )
    db.commit()
    db.refresh(source)
    return _to_response(db, source)


def get_source_detail(db: Session, source_id: UUID) -> DataSourceResponse:
    return _to_response(db, get_source_or_404(db, source_id))


def update_source(
    db: Session, source_id: UUID, payload: DataSourceUpdate, user: User
) -> DataSourceResponse:
    source = get_source_or_404(db, source_id)
    data = payload.model_dump(exclude_unset=True)
    for k, v in data.items():
        setattr(source, k, v)
    db.add(
        AuditLog(
            user_id=user.id,
            action="source.updated",
            resource_type="data_source",
            resource_id=str(source.id),
            details={"updated_fields": list(data.keys())},
        )
    )
    db.commit()
    db.refresh(source)
    return _to_response(db, source)


def delete_source(db: Session, source_id: UUID, user: User) -> None:
    source = get_source_or_404(db, source_id)
    name = source.name
    db.delete(source)
    db.add(
        AuditLog(
            user_id=user.id,
            action="source.deleted",
            resource_type="data_source",
            resource_id=str(source_id),
            details={"name": name},
        )
    )
    db.commit()


def link_source_to_project(
    db: Session, project_id: UUID, source_id: UUID, user: User
) -> DataSourceResponse:
    proj = db.scalar(select(ResearchProject).where(ResearchProject.id == project_id))
    if not proj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    source = get_source_or_404(db, source_id)
    existing = db.scalar(
        select(ProjectSource).where(
            ProjectSource.project_id == project_id, ProjectSource.source_id == source_id
        )
    )
    if not existing:
        db.add(ProjectSource(project_id=project_id, source_id=source_id))
        db.add(
            AuditLog(
                user_id=user.id,
                action="project.source_linked",
                resource_type="research_project",
                resource_id=str(project_id),
                details={"source_id": str(source_id), "source_name": source.name},
            )
        )
        db.commit()
    return _to_response(db, source)
