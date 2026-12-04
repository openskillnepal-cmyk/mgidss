from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.database import get_db
from app.models import User, UserSession
from app.schemas.geography import (
    GeographicBoundaryCreate,
    GeographicBoundaryResponse,
    GeographicEntityCreate,
    GeographicEntityResponse,
    GeographicEntityUpdate,
    GeographicRelationshipCreate,
    GeographicRelationshipResponse,
)
from app.services import geography_service

router = APIRouter(prefix="/geographies", tags=["geographies"])


@router.get("", response_model=list[GeographicEntityResponse])
def list_geographies(
    entity_type: str | None = Query(default=None),
    country_code: str | None = Query(default=None),
    parent_id: UUID | None = Query(default=None),
    search: str | None = Query(default=None),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[GeographicEntityResponse]:
    return geography_service.list_geographies(
        db,
        entity_type=entity_type,
        country_code=country_code,
        parent_id=parent_id,
        search=search,
    )


@router.post("", response_model=GeographicEntityResponse, status_code=status.HTTP_201_CREATED)
def create_geography(
    payload: GeographicEntityCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> GeographicEntityResponse:
    return geography_service.create_geography(db, payload, current[0])


@router.get("/{geography_id}", response_model=GeographicEntityResponse)
def get_geography(
    geography_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> GeographicEntityResponse:
    return geography_service.get_geography_or_404(db, geography_id)


@router.patch("/{geography_id}", response_model=GeographicEntityResponse)
def update_geography(
    geography_id: UUID,
    payload: GeographicEntityUpdate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> GeographicEntityResponse:
    return geography_service.update_geography(db, geography_id, payload, current[0])


@router.get("/{geography_id}/children", response_model=list[GeographicEntityResponse])
def get_geography_children(
    geography_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[GeographicEntityResponse]:
    return geography_service.get_geography_children(db, geography_id)


@router.get("/{geography_id}/boundaries", response_model=list[GeographicBoundaryResponse])
def list_geography_boundaries(
    geography_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[GeographicBoundaryResponse]:
    return geography_service.list_geography_boundaries(db, geography_id)


@router.post(
    "/{geography_id}/boundaries",
    response_model=GeographicBoundaryResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_geography_boundary(
    geography_id: UUID,
    payload: GeographicBoundaryCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> GeographicBoundaryResponse:
    return geography_service.add_geography_boundary(db, geography_id, payload, current[0])


@router.post(
    "/relationships",
    response_model=GeographicRelationshipResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_geography_relationship(
    payload: GeographicRelationshipCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> GeographicRelationshipResponse:
    return geography_service.create_geography_relationship(db, payload, current[0])
