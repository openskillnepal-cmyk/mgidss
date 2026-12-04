from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.database import get_db
from app.models import User, UserSession
from app.schemas.auth import MessageResponse
from app.schemas.dashboard import ActivityItemResponse
from app.schemas.project import (
    ObjectiveCreate,
    ObjectiveResponse,
    ObjectiveUpdate,
    ProjectGeographyInput,
    QuestionCreate,
    QuestionResponse,
    QuestionUpdate,
    ResearchProjectCreate,
    ResearchProjectDetail,
    ResearchProjectSummary,
    ResearchProjectUpdate,
    TopicCreate,
    TopicResponse,
)
from app.services import project_service

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ResearchProjectSummary])
def list_projects(
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ResearchProjectSummary]:
    return project_service.list_projects(
        db, status_filter=status_filter, search=search, limit=limit, offset=offset
    )


@router.post("", response_model=ResearchProjectDetail, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ResearchProjectCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ResearchProjectDetail:
    return project_service.create_project(db, payload, current[0])


@router.get("/{project_id}", response_model=ResearchProjectDetail)
def get_project(
    project_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResearchProjectDetail:
    return project_service.get_project_detail(db, project_id)


@router.patch("/{project_id}", response_model=ResearchProjectDetail)
def update_project(
    project_id: UUID,
    payload: ResearchProjectUpdate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ResearchProjectDetail:
    return project_service.update_project(db, project_id, payload, current[0])


@router.delete("/{project_id}", response_model=MessageResponse)
def delete_project(
    project_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    project_service.delete_project(db, project_id, current[0])
    return MessageResponse(message="Research project deleted.")


@router.post("/{project_id}/geographies", response_model=ResearchProjectDetail)
def add_project_geography(
    project_id: UUID,
    payload: ProjectGeographyInput,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ResearchProjectDetail:
    return project_service.add_project_geography(db, project_id, payload, current[0])


@router.delete(
    "/{project_id}/geographies/{geography_entity_id}",
    response_model=ResearchProjectDetail,
)
def remove_project_geography(
    project_id: UUID,
    geography_entity_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ResearchProjectDetail:
    return project_service.remove_project_geography(
        db, project_id, geography_entity_id, current[0]
    )


@router.post(
    "/{project_id}/objectives",
    response_model=ObjectiveResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_objective(
    project_id: UUID,
    payload: ObjectiveCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ObjectiveResponse:
    return project_service.add_objective(db, project_id, payload, current[0])


@router.patch("/{project_id}/objectives/{objective_id}", response_model=ObjectiveResponse)
def update_objective(
    project_id: UUID,
    objective_id: UUID,
    payload: ObjectiveUpdate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ObjectiveResponse:
    return project_service.update_objective(db, project_id, objective_id, payload, current[0])


@router.delete("/{project_id}/objectives/{objective_id}", response_model=MessageResponse)
def delete_objective(
    project_id: UUID,
    objective_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    project_service.delete_objective(db, project_id, objective_id, current[0])
    return MessageResponse(message="Objective deleted.")


@router.post(
    "/{project_id}/questions",
    response_model=QuestionResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_question(
    project_id: UUID,
    payload: QuestionCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> QuestionResponse:
    return project_service.add_question(db, project_id, payload, current[0])


@router.patch("/{project_id}/questions/{question_id}", response_model=QuestionResponse)
def update_question(
    project_id: UUID,
    question_id: UUID,
    payload: QuestionUpdate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> QuestionResponse:
    return project_service.update_question(db, project_id, question_id, payload, current[0])


@router.delete("/{project_id}/questions/{question_id}", response_model=MessageResponse)
def delete_question(
    project_id: UUID,
    question_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    project_service.delete_question(db, project_id, question_id, current[0])
    return MessageResponse(message="Question deleted.")


@router.post(
    "/{project_id}/topics",
    response_model=TopicResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_topic(
    project_id: UUID,
    payload: TopicCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> TopicResponse:
    return project_service.add_topic(db, project_id, payload, current[0])


@router.delete("/{project_id}/topics/{topic_id}", response_model=MessageResponse)
def delete_topic(
    project_id: UUID,
    topic_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> MessageResponse:
    project_service.delete_topic(db, project_id, topic_id, current[0])
    return MessageResponse(message="Topic deleted.")


@router.get("/{project_id}/activity", response_model=list[ActivityItemResponse])
def get_project_activity(
    project_id: UUID,
    limit: int = Query(default=30, ge=1, le=100),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ActivityItemResponse]:
    return project_service.get_project_activity(db, project_id, limit=limit)
