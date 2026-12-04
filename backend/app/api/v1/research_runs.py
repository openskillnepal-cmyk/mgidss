from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_session, get_current_user
from app.core.config import get_settings
from app.core.database import get_db
from app.models import AuditLog, ResearchRun, ResearchRunError, ResearchRunSource, User, UserSession
from app.research.agent import execute_research_run
from app.research.ai_provider import OllamaAIProvider
from app.schemas.research_agent import (
    AIProviderStatusResponse,
    ResearchRunCreate,
    ResearchRunErrorResponse,
    ResearchRunResponse,
    ResearchRunSourceResponse,
)

router = APIRouter(prefix="/research-runs", tags=["research-runs"])


def _get_run_or_404(db: Session, run_id: UUID) -> ResearchRun:
    run = db.scalar(select(ResearchRun).where(ResearchRun.id == run_id))
    if not run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Research run not found."
        )
    return run


@router.get("/ai-status", response_model=AIProviderStatusResponse)
def ai_provider_status(_: User = Depends(get_current_user)) -> AIProviderStatusResponse:
    settings = get_settings()
    configured = getattr(settings, "AI_PROVIDER", "none")
    ollama_ok = OllamaAIProvider().is_available() if configured == "ollama" else False
    return AIProviderStatusResponse(
        configured_provider=configured,
        ollama_available=ollama_ok,
        fallback_active=not ollama_ok,
    )


@router.get("", response_model=list[ResearchRunResponse])
def list_research_runs(
    project_id: UUID | None = Query(default=None),
    limit: int = Query(default=30, ge=1, le=100),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ResearchRunResponse]:
    stmt = select(ResearchRun)
    if project_id is not None:
        stmt = stmt.where(ResearchRun.project_id == project_id)
    stmt = stmt.order_by(ResearchRun.created_at.desc()).limit(limit)
    return list(db.scalars(stmt).all())


@router.post("", response_model=ResearchRunResponse, status_code=status.HTTP_201_CREATED)
def start_research_run(
    payload: ResearchRunCreate,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ResearchRunResponse:
    return execute_research_run(
        db=db,
        project_id=payload.project_id,
        user=current[0],
        enable_web_search=payload.enable_web_search,
        rss_feed_urls=payload.rss_feed_urls,
        max_results_per_query=payload.max_results_per_query,
    )


@router.get("/{run_id}", response_model=ResearchRunResponse)
def get_research_run(
    run_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResearchRunResponse:
    return _get_run_or_404(db, run_id)


@router.post("/{run_id}/cancel", response_model=ResearchRunResponse)
def cancel_research_run(
    run_id: UUID,
    current: tuple[User, UserSession] = Depends(get_current_session),
    db: Session = Depends(get_db),
) -> ResearchRunResponse:
    run = _get_run_or_404(db, run_id)
    if run.status in ("Completed", "Failed", "Cancelled"):
        return run
    run.status = "Cancelled"
    run.progress_stage = "Cancelled"
    run.completed_at = datetime.now(timezone.utc)
    db.add(
        AuditLog(
            user_id=current[0].id,
            action="research_run.cancelled",
            resource_type="research_run",
            resource_id=str(run.id),
        )
    )
    db.commit()
    db.refresh(run)
    return run


@router.get("/{run_id}/sources", response_model=list[ResearchRunSourceResponse])
def get_research_run_sources(
    run_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ResearchRunSourceResponse]:
    _get_run_or_404(db, run_id)
    return list(
        db.scalars(
            select(ResearchRunSource)
            .where(ResearchRunSource.run_id == run_id)
            .order_by(ResearchRunSource.in_preferred_window.desc(), ResearchRunSource.created_at.asc())
        ).all()
    )


@router.get("/{run_id}/errors", response_model=list[ResearchRunErrorResponse])
def get_research_run_errors(
    run_id: UUID,
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ResearchRunErrorResponse]:
    _get_run_or_404(db, run_id)
    return list(
        db.scalars(
            select(ResearchRunError)
            .where(ResearchRunError.run_id == run_id)
            .order_by(ResearchRunError.created_at.asc())
        ).all()
    )
