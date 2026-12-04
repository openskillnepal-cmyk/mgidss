import hashlib
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import (
    AuditLog,
    DataSource,
    EvidenceGeography,
    EvidenceRecord,
    GeographicEntity,
    ImportedDataset,
    ImportedDocument,
    ResearchProject,
    User,
)
from app.schemas.data_management import EvidenceCreate, EvidenceResponse, EvidenceUpdate


def _compute_content_hash(content: str) -> str:
    normalized = " ".join(content.strip().lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _to_response(db: Session, ev: EvidenceRecord, is_dup: bool = False) -> EvidenceResponse:
    geo_ids = list(
        db.scalars(
            select(EvidenceGeography.geographic_entity_id).where(
                EvidenceGeography.evidence_id == ev.id
            )
        ).all()
    )
    return EvidenceResponse(
        id=ev.id,
        project_id=ev.project_id,
        source_id=ev.source_id,
        document_id=ev.document_id,
        dataset_id=ev.dataset_id,
        title=ev.title,
        description=ev.description,
        evidence_type=ev.evidence_type,
        extracted_content=ev.extracted_content,
        supporting_reference=ev.supporting_reference,
        publication_date=ev.publication_date,
        data_period_start=ev.data_period_start,
        data_period_end=ev.data_period_end,
        collection_method=ev.collection_method,
        verification_status=ev.verification_status,
        review_status=ev.review_status,
        confidence_level=ev.confidence_level,
        confidence_justification=ev.confidence_justification,
        limitations_notes=ev.limitations_notes,
        content_hash=ev.content_hash,
        is_potential_duplicate=is_dup,
        geographic_entity_ids=geo_ids,
        created_at=ev.created_at,
        updated_at=ev.updated_at,
    )


def get_evidence_or_404(db: Session, evidence_id: UUID) -> EvidenceRecord:
    ev = db.scalar(select(EvidenceRecord).where(EvidenceRecord.id == evidence_id))
    if not ev:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Evidence record not found."
        )
    return ev


def list_evidence(
    db: Session,
    project_id: UUID | None = None,
    evidence_type: str | None = None,
    verification_status: str | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[EvidenceResponse]:
    stmt = select(EvidenceRecord)
    if project_id is not None:
        stmt = stmt.where(EvidenceRecord.project_id == project_id)
    if evidence_type:
        stmt = stmt.where(EvidenceRecord.evidence_type == evidence_type)
    if verification_status:
        stmt = stmt.where(EvidenceRecord.verification_status == verification_status)
    if search:
        stmt = stmt.where(EvidenceRecord.title.ilike(f"%{search.strip()}%"))
    stmt = stmt.order_by(EvidenceRecord.created_at.desc()).limit(limit).offset(offset)
    rows = list(db.scalars(stmt).all())
    return [_to_response(db, r) for r in rows]


def create_evidence(db: Session, payload: EvidenceCreate, user: User) -> EvidenceResponse:
    proj = db.scalar(select(ResearchProject).where(ResearchProject.id == payload.project_id))
    if not proj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    if payload.source_id is not None:
        if not db.scalar(select(DataSource).where(DataSource.id == payload.source_id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Data source not found."
            )
    if payload.document_id is not None:
        if not db.scalar(select(ImportedDocument).where(ImportedDocument.id == payload.document_id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Imported document not found."
            )
    if payload.dataset_id is not None:
        if not db.scalar(select(ImportedDataset).where(ImportedDataset.id == payload.dataset_id)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Imported dataset not found."
            )

    content_hash = _compute_content_hash(payload.extracted_content)
    existing_dup = db.scalar(
        select(EvidenceRecord).where(
            EvidenceRecord.project_id == payload.project_id,
            EvidenceRecord.content_hash == content_hash,
        )
    )

    # Never auto-upgrade verification_status; all new evidence starts Unverified / Pending
    ev = EvidenceRecord(
        project_id=payload.project_id,
        source_id=payload.source_id,
        document_id=payload.document_id,
        dataset_id=payload.dataset_id,
        title=payload.title.strip(),
        description=payload.description,
        evidence_type=payload.evidence_type,
        extracted_content=payload.extracted_content.strip(),
        supporting_reference=payload.supporting_reference,
        publication_date=payload.publication_date,
        data_period_start=payload.data_period_start,
        data_period_end=payload.data_period_end,
        collection_method=payload.collection_method,
        verification_status="Unverified",
        review_status="Pending",
        confidence_level=payload.confidence_level,
        confidence_justification=payload.confidence_justification,
        limitations_notes=payload.limitations_notes,
        content_hash=content_hash,
        created_by=user.id,
    )
    db.add(ev)
    db.flush()

    for gid in payload.geographic_entity_ids:
        geo = db.scalar(select(GeographicEntity).where(GeographicEntity.id == gid))
        if not geo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Geographic entity {gid} not found.",
            )
        db.add(EvidenceGeography(evidence_id=ev.id, geographic_entity_id=gid))

    db.add(
        AuditLog(
            user_id=user.id,
            action="evidence.created",
            resource_type="evidence_record",
            resource_id=str(ev.id),
            details={
                "project_id": str(payload.project_id),
                "evidence_type": ev.evidence_type,
                "is_potential_duplicate": existing_dup is not None,
            },
        )
    )
    db.commit()
    db.refresh(ev)
    return _to_response(db, ev, is_dup=existing_dup is not None)


def update_evidence(
    db: Session, evidence_id: UUID, payload: EvidenceUpdate, user: User
) -> EvidenceResponse:
    ev = get_evidence_or_404(db, evidence_id)
    data = payload.model_dump(exclude_unset=True)
    if "extracted_content" in data and data["extracted_content"]:
        data["content_hash"] = _compute_content_hash(data["extracted_content"])
    for k, v in data.items():
        setattr(ev, k, v)

    db.add(
        AuditLog(
            user_id=user.id,
            action="evidence.updated",
            resource_type="evidence_record",
            resource_id=str(ev.id),
            details={"updated_fields": list(data.keys())},
        )
    )
    db.commit()
    db.refresh(ev)
    return _to_response(db, ev)


def delete_evidence(db: Session, evidence_id: UUID, user: User) -> None:
    ev = get_evidence_or_404(db, evidence_id)
    title = ev.title
    db.delete(ev)
    db.add(
        AuditLog(
            user_id=user.id,
            action="evidence.deleted",
            resource_type="evidence_record",
            resource_id=str(evidence_id),
            details={"title": title},
        )
    )
    db.commit()
