from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models import User
from app.schemas.dashboard import ActivityItemResponse, DashboardSummaryResponse
from app.services.dashboard_service import get_dashboard_summary, get_recent_activity

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummaryResponse)
def dashboard_summary(
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> DashboardSummaryResponse:
    """Return real-time dashboard metrics from PostgreSQL."""
    return get_dashboard_summary(db)


@router.get("/activity", response_model=list[ActivityItemResponse])
def dashboard_activity(
    limit: int = Query(default=15, ge=1, le=50),
    _: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ActivityItemResponse]:
    """Return recent audit activity records."""
    return get_recent_activity(db, limit=limit)
