from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.database import get_db
from app.models import User, UserSession
from app.schemas.auth import MessageResponse
from app.schemas.data_management import DataSourceCreate, DataSourceResponse, DataSourceUpdate
from app.services import source_service

router = APIRouter(prefix="/sources", tags=["sources"])


@router.get("", response_model=list[DataSourceResponse])
def list_sources(
    project_id: UUID | None = Query(default=None),
    source_type: str | None = Query(default=None),
    search: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[DataSourceResponse]:
    return source_service.list_sources(
        db,
        project_id=project_id,
        source_type=source_type,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.post("", response_model=DataSourceResponse, status_code=status.HTTP_201_CREATED)
def create_source(
    payload: DataSourceCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> DataSourceResponse:
    return source_service.create_source(db, payload, current[0])


@router.get("/{source_id}", response_model=DataSourceResponse)
def get_source(
    source_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DataSourceResponse:
    return source_service.get_source_detail(db, source_id)


@router.patch("/{source_id}", response_model=DataSourceResponse)
def update_source(
    source_id: UUID,
    payload: DataSourceUpdate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> DataSourceResponse:
    return source_service.update_source(db, source_id, payload, current[0])


@router.delete("/{source_id}", response_model=MessageResponse)
def delete_source(
    source_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    source_service.delete_source(db, source_id, current[0])
    return MessageResponse(message="Data source deleted.")


@router.post("/{source_id}/projects/{project_id}", response_model=DataSourceResponse)
def link_source_to_project(
    source_id: UUID,
    project_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> DataSourceResponse:
    return source_service.link_source_to_project(db, project_id, source_id, current[0])
