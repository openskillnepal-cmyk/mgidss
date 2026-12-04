import calendar
from datetime import date, datetime, timezone
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    AuditLog,
    EvidenceRecord,
    GeographicEntity,
    ImportedDocument,
    ResearchObjective,
    ResearchProject,
    ResearchProjectGeography,
    ResearchQuestion,
    ResearchTopic,
    User,
)
from app.schemas.dashboard import ActivityItemResponse
from app.schemas.project import (
    ObjectiveCreate,
    ObjectiveUpdate,
    ProjectGeographyInput,
    ProjectGeographyResponse,
    QuestionCreate,
    QuestionUpdate,
    ResearchProjectCreate,
    ResearchProjectDetail,
    ResearchProjectUpdate,
    TopicCreate,
)


def calculate_default_evidence_period(research_date: date) -> tuple[date, date]:
    """Dynamically calculate the 12 months preceding research_date."""
    target_year = research_date.year - 1
    max_day = calendar.monthrange(target_year, research_date.month)[1]
    start_day = min(research_date.day, max_day)
    start_date = date(target_year, research_date.month, start_day)
    return start_date, research_date


def get_project_or_404(db: Session, project_id: UUID) -> ResearchProject:
    project = db.scalar(select(ResearchProject).where(ResearchProject.id == project_id))
    if not project:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Research project not found.",
        )
    return project


def _build_project_detail(db: Session, project: ResearchProject) -> ResearchProjectDetail:
    geo_rows = db.execute(
        select(ResearchProjectGeography, GeographicEntity)
        .join(
            GeographicEntity,
            ResearchProjectGeography.geographic_entity_id == GeographicEntity.id,
        )
        .where(ResearchProjectGeography.project_id == project.id)
        .order_by(ResearchProjectGeography.created_at.asc())
    ).all()

    geographies = [
        ProjectGeographyResponse(
            id=link.id,
            project_id=link.project_id,
            geographic_entity_id=link.geographic_entity_id,
            role=link.role,
            entity_name=entity.name,
            entity_type=entity.entity_type,
            country_code=entity.country_code,
            created_at=link.created_at,
        )
        for link, entity in geo_rows
    ]

    objectives = list(
        db.scalars(
            select(ResearchObjective)
            .where(ResearchObjective.project_id == project.id)
            .order_by(ResearchObjective.priority.asc(), ResearchObjective.created_at.asc())
        ).all()
    )
    questions = list(
        db.scalars(
            select(ResearchQuestion)
            .where(ResearchQuestion.project_id == project.id)
            .order_by(ResearchQuestion.priority.asc(), ResearchQuestion.created_at.asc())
        ).all()
    )
    topics = list(
        db.scalars(
            select(ResearchTopic)
            .where(ResearchTopic.project_id == project.id)
            .order_by(ResearchTopic.created_at.asc())
        ).all()
    )

    docs_count = (
        db.scalar(
            select(func.count(ImportedDocument.id)).where(
                ImportedDocument.project_id == project.id
            )
        )
        or 0
    )
    evidence_count = (
        db.scalar(
            select(func.count(EvidenceRecord.id)).where(EvidenceRecord.project_id == project.id)
        )
        or 0
    )

    return ResearchProjectDetail(
        id=project.id,
        title=project.title,
        description=project.description,
        status=project.status,
        research_date=project.research_date,
        evidence_period_start=project.evidence_period_start,
        evidence_period_end=project.evidence_period_end,
        is_custom_evidence_period=project.is_custom_evidence_period,
        research_methodology=project.research_methodology,
        target_audience=project.target_audience,
        intended_publication_type=project.intended_publication_type,
        is_comparative=project.is_comparative,
        created_by=project.created_by,
        created_at=project.created_at,
        updated_at=project.updated_at,
        geographies=geographies,
        objectives=objectives,
        questions=questions,
        topics=topics,
        imported_documents_count=docs_count,
        evidence_records_count=evidence_count,
    )


def list_projects(
    db: Session,
    status_filter: str | None = None,
    search: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[ResearchProject]:
    stmt = select(ResearchProject)
    if status_filter:
        stmt = stmt.where(ResearchProject.status == status_filter)
    if search:
        stmt = stmt.where(ResearchProject.title.ilike(f"%{search.strip()}%"))
    stmt = stmt.order_by(ResearchProject.updated_at.desc()).limit(limit).offset(offset)
    return list(db.scalars(stmt).all())


def create_project(
    db: Session,
    payload: ResearchProjectCreate,
    user: User,
) -> ResearchProjectDetail:
    research_date = payload.research_date or datetime.now(timezone.utc).date()
    default_start, default_end = calculate_default_evidence_period(research_date)

    if payload.evidence_period_start is not None or payload.evidence_period_end is not None:
        ev_start = payload.evidence_period_start or default_start
        ev_end = payload.evidence_period_end or default_end
        if ev_start > ev_end:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="evidence_period_start must be on or before evidence_period_end.",
            )
        is_custom_period = payload.is_custom_evidence_period or (
            ev_start != default_start or ev_end != default_end
        )
    else:
        ev_start, ev_end = default_start, default_end
        is_custom_period = False

    is_comparative = payload.is_comparative or len(payload.geographies) > 1

    project = ResearchProject(
        title=payload.title.strip(),
        description=payload.description,
        status=payload.status,
        research_date=research_date,
        evidence_period_start=ev_start,
        evidence_period_end=ev_end,
        is_custom_evidence_period=is_custom_period,
        research_methodology=payload.research_methodology,
        target_audience=payload.target_audience,
        intended_publication_type=payload.intended_publication_type,
        is_comparative=is_comparative,
        created_by=user.id,
    )
    db.add(project)
    db.flush()

    for geo_item in payload.geographies:
        entity = db.scalar(
            select(GeographicEntity).where(GeographicEntity.id == geo_item.geographic_entity_id)
        )
        if not entity:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Geographic entity {geo_item.geographic_entity_id} not found.",
            )
        db.add(
            ResearchProjectGeography(
                project_id=project.id,
                geographic_entity_id=geo_item.geographic_entity_id,
                role=geo_item.role,
            )
        )

    for obj in payload.objectives:
        db.add(
            ResearchObjective(
                project_id=project.id,
                title=obj.title.strip(),
                description=obj.description,
                priority=obj.priority,
            )
        )

    for q in payload.questions:
        db.add(
            ResearchQuestion(
                project_id=project.id,
                question_text=q.question_text.strip(),
                topic=q.topic,
                priority=q.priority,
                status=q.status,
            )
        )

    for t in payload.topics:
        db.add(
            ResearchTopic(
                project_id=project.id,
                name=t.name.strip(),
                description=t.description,
            )
        )

    db.add(
        AuditLog(
            user_id=user.id,
            action="project.created",
            resource_type="research_project",
            resource_id=str(project.id),
            details={
                "title": project.title,
                "research_date": project.research_date.isoformat(),
                "evidence_period_start": project.evidence_period_start.isoformat(),
                "evidence_period_end": project.evidence_period_end.isoformat(),
            },
        )
    )
    db.commit()
    db.refresh(project)
    return _build_project_detail(db, project)


def get_project_detail(db: Session, project_id: UUID) -> ResearchProjectDetail:
    project = get_project_or_404(db, project_id)
    return _build_project_detail(db, project)


def update_project(
    db: Session,
    project_id: UUID,
    payload: ResearchProjectUpdate,
    user: User,
) -> ResearchProjectDetail:
    project = get_project_or_404(db, project_id)
    data = payload.model_dump(exclude_unset=True)

    # If research_date changes and user did not pass custom period overrides, recalculate 12-month window
    if "research_date" in data and data["research_date"] is not None:
        new_rdate = data["research_date"]
        if (
            "evidence_period_start" not in data
            and "evidence_period_end" not in data
            and not project.is_custom_evidence_period
        ):
            ev_start, ev_end = calculate_default_evidence_period(new_rdate)
            data["evidence_period_start"] = ev_start
            data["evidence_period_end"] = ev_end

    for key, value in data.items():
        setattr(project, key, value)

    if project.evidence_period_start > project.evidence_period_end:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="evidence_period_start must be on or before evidence_period_end.",
        )

    db.add(
        AuditLog(
            user_id=user.id,
            action="project.updated",
            resource_type="research_project",
            resource_id=str(project.id),
            details={"updated_fields": list(data.keys()), "status": project.status},
        )
    )
    db.commit()
    db.refresh(project)
    return _build_project_detail(db, project)


def delete_project(db: Session, project_id: UUID, user: User) -> None:
    project = get_project_or_404(db, project_id)
    title = project.title
    db.delete(project)
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.deleted",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"title": title},
        )
    )
    db.commit()


def add_project_geography(
    db: Session,
    project_id: UUID,
    payload: ProjectGeographyInput,
    user: User,
) -> ResearchProjectDetail:
    project = get_project_or_404(db, project_id)
    entity = db.scalar(
        select(GeographicEntity).where(GeographicEntity.id == payload.geographic_entity_id)
    )
    if not entity:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Geographic entity not found.",
        )

    existing = db.scalar(
        select(ResearchProjectGeography).where(
            ResearchProjectGeography.project_id == project.id,
            ResearchProjectGeography.geographic_entity_id == payload.geographic_entity_id,
        )
    )
    if existing:
        existing.role = payload.role
    else:
        db.add(
            ResearchProjectGeography(
                project_id=project.id,
                geographic_entity_id=payload.geographic_entity_id,
                role=payload.role,
            )
        )
    db.flush()

    geo_count = (
        db.scalar(
            select(func.count(ResearchProjectGeography.id)).where(
                ResearchProjectGeography.project_id == project.id
            )
        )
        or 0
    )
    if geo_count > 1:
        project.is_comparative = True

    db.add(
        AuditLog(
            user_id=user.id,
            action="project.geography_added",
            resource_type="research_project",
            resource_id=str(project.id),
            details={"geographic_entity_id": str(entity.id), "name": entity.name, "role": payload.role},
        )
    )
    db.commit()
    return _build_project_detail(db, project)


def remove_project_geography(
    db: Session,
    project_id: UUID,
    geography_entity_id: UUID,
    user: User,
) -> ResearchProjectDetail:
    project = get_project_or_404(db, project_id)
    link = db.scalar(
        select(ResearchProjectGeography).where(
            ResearchProjectGeography.project_id == project.id,
            ResearchProjectGeography.geographic_entity_id == geography_entity_id,
        )
    )
    if not link:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project geography link not found.",
        )
    db.delete(link)
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.geography_removed",
            resource_type="research_project",
            resource_id=str(project.id),
            details={"geographic_entity_id": str(geography_entity_id)},
        )
    )
    db.commit()
    return _build_project_detail(db, project)


def add_objective(
    db: Session, project_id: UUID, payload: ObjectiveCreate, user: User
) -> ResearchObjective:
    get_project_or_404(db, project_id)
    obj = ResearchObjective(
        project_id=project_id,
        title=payload.title.strip(),
        description=payload.description,
        priority=payload.priority,
    )
    db.add(obj)
    db.flush()
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.objective_added",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"objective_id": str(obj.id), "title": obj.title},
        )
    )
    db.commit()
    db.refresh(obj)
    return obj


def update_objective(
    db: Session, project_id: UUID, objective_id: UUID, payload: ObjectiveUpdate, user: User
) -> ResearchObjective:
    obj = db.scalar(
        select(ResearchObjective).where(
            ResearchObjective.id == objective_id, ResearchObjective.project_id == project_id
        )
    )
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Objective not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(obj, k, v)
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.objective_updated",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"objective_id": str(obj.id)},
        )
    )
    db.commit()
    db.refresh(obj)
    return obj


def delete_objective(db: Session, project_id: UUID, objective_id: UUID, user: User) -> None:
    obj = db.scalar(
        select(ResearchObjective).where(
            ResearchObjective.id == objective_id, ResearchObjective.project_id == project_id
        )
    )
    if not obj:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Objective not found.")
    db.delete(obj)
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.objective_deleted",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"objective_id": str(objective_id)},
        )
    )
    db.commit()


def add_question(
    db: Session, project_id: UUID, payload: QuestionCreate, user: User
) -> ResearchQuestion:
    get_project_or_404(db, project_id)
    q = ResearchQuestion(
        project_id=project_id,
        question_text=payload.question_text.strip(),
        topic=payload.topic,
        priority=payload.priority,
        status=payload.status,
    )
    db.add(q)
    db.flush()
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.question_added",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"question_id": str(q.id)},
        )
    )
    db.commit()
    db.refresh(q)
    return q


def update_question(
    db: Session, project_id: UUID, question_id: UUID, payload: QuestionUpdate, user: User
) -> ResearchQuestion:
    q = db.scalar(
        select(ResearchQuestion).where(
            ResearchQuestion.id == question_id, ResearchQuestion.project_id == project_id
        )
    )
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(q, k, v)
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.question_updated",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"question_id": str(q.id)},
        )
    )
    db.commit()
    db.refresh(q)
    return q


def delete_question(db: Session, project_id: UUID, question_id: UUID, user: User) -> None:
    q = db.scalar(
        select(ResearchQuestion).where(
            ResearchQuestion.id == question_id, ResearchQuestion.project_id == project_id
        )
    )
    if not q:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Question not found.")
    db.delete(q)
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.question_deleted",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"question_id": str(question_id)},
        )
    )
    db.commit()


def add_topic(db: Session, project_id: UUID, payload: TopicCreate, user: User) -> ResearchTopic:
    get_project_or_404(db, project_id)
    topic = ResearchTopic(
        project_id=project_id,
        name=payload.name.strip(),
        description=payload.description,
    )
    db.add(topic)
    db.flush()
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.topic_added",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"topic_id": str(topic.id), "name": topic.name},
        )
    )
    db.commit()
    db.refresh(topic)
    return topic


def delete_topic(db: Session, project_id: UUID, topic_id: UUID, user: User) -> None:
    topic = db.scalar(
        select(ResearchTopic).where(
            ResearchTopic.id == topic_id, ResearchTopic.project_id == project_id
        )
    )
    if not topic:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Topic not found.")
    db.delete(topic)
    db.add(
        AuditLog(
            user_id=user.id,
            action="project.topic_deleted",
            resource_type="research_project",
            resource_id=str(project_id),
            details={"topic_id": str(topic_id)},
        )
    )
    db.commit()


def get_project_activity(
    db: Session, project_id: UUID, limit: int = 30
) -> list[ActivityItemResponse]:
    get_project_or_404(db, project_id)
    rows = db.execute(
        select(AuditLog, User.full_name)
        .outerjoin(User, AuditLog.user_id == User.id)
        .where(
            AuditLog.resource_type == "research_project",
            AuditLog.resource_id == str(project_id),
        )
        .order_by(AuditLog.created_at.desc())
        .limit(limit)
    ).all()

    return [
        ActivityItemResponse(
            id=log.id,
            user_id=log.user_id,
            actor_name=full_name,
            action=log.action,
            resource_type=log.resource_type,
            resource_id=log.resource_id,
            details=log.details,
            created_at=log.created_at,
        )
        for log, full_name in rows
    ]
