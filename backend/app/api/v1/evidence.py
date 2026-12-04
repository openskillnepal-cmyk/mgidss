from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.database import get_db
from app.models import User, UserSession
from app.schemas.auth import MessageResponse
from app.schemas.data_management import EvidenceCreate, EvidenceResponse, EvidenceUpdate
from app.services import evidence_service

router = APIRouter(prefix="/evidence", tags=["evidence"])


@router.get("", response_model=list[EvidenceResponse])
def list_evidence(
    project_id: UUID | None = Query(default=None),
    evidence_type: str | None = Query(default=None),
    verification_status: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[EvidenceResponse]:
    return evidence_service.list_evidence(
        db,
        project_id=project_id,
        evidence_type=evidence_type,
        verification_status=verification_status,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=EvidenceResponse, status_code=status.HTTP_201_CREATED)
def create_evidence(
    payload: EvidenceCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> EvidenceResponse:
    return evidence_service.create_evidence(db, payload, current[0])


@router.get("/{evidence_id}", response_model=EvidenceResponse)
def get_evidence(
    evidence_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> EvidenceResponse:
    ev = evidence_service.get_evidence_or_404(db, evidence_id)
    return evidence_service._to_response(db, ev)


@router.patch("/{evidence_id}", response_model=EvidenceResponse)
def update_evidence(
    evidence_id: UUID,
    payload: EvidenceUpdate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> EvidenceResponse:
    return evidence_service.update_evidence(db, evidence_id, payload, current[0])


@router.delete("/{evidence_id}", response_model=MessageResponse)
def delete_evidence(
    evidence_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    evidence_service.delete_evidence(db, evidence_id, current[0])
    return MessageResponse(message="Evidence record deleted.")


@router.post("/{evidence_id}/approve", response_model=EvidenceResponse)
def approve_evidence(
    evidence_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> EvidenceResponse:
    from app.schemas.data_management import EvidenceUpdate

    return evidence_service.update_evidence(
        db,
        evidence_id,
        EvidenceUpdate(review_status="Approved", verification_status="Verified"),
        current[0],
    )


@router.post("/{evidence_id}/reject", response_model=EvidenceResponse)
def reject_evidence(
    evidence_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> EvidenceResponse:
    from app.schemas.data_management import EvidenceUpdate

    return evidence_service.update_evidence(
        db,
        evidence_id,
        EvidenceUpdate(review_status="Rejected", verification_status="Rejected"),
        current[0],
    )
