from decimal import Decimal

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import (
    AuditLog,
    EvidenceRecord,
    ImportedDocument,
    Order,
    Publication,
    ResearchProject,
    ResearchRun,
    User,
)
from app.schemas.dashboard import ActivityItemResponse, DashboardSummaryResponse

ACTIVE_PROJECT_STATUSES = (
    "Ready for Research",
    "Researching",
    "Data Review",
    "Analysis",
    "Publication Draft",
)


def get_dashboard_summary(db: Session) -> DashboardSummaryResponse:
    """Compute real-time dashboard counts directly from PostgreSQL tables."""
    total_projects = db.scalar(select(func.count(ResearchProject.id))) or 0
    active_projects = (
        db.scalar(
            select(func.count(ResearchProject.id)).where(
                ResearchProject.status.in_(ACTIVE_PROJECT_STATUSES)
            )
        )
        or 0
    )
    completed_projects = (
        db.scalar(select(func.count(ResearchProject.id)).where(ResearchProject.status == "Completed"))
        or 0
    )
    awaiting_review_projects = (
        db.scalar(
            select(func.count(ResearchProject.id)).where(
                ResearchProject.status == "Awaiting Approval"
            )
        )
        or 0
    )

    total_imported_documents = db.scalar(select(func.count(ImportedDocument.id))) or 0
    total_evidence_records = db.scalar(select(func.count(EvidenceRecord.id))) or 0

    research_tasks_in_progress = (
        db.scalar(
            select(func.count(ResearchRun.id)).where(ResearchRun.status.in_(("Queued", "Running")))
        )
        or 0
    )
    completed_research_reports = (
        db.scalar(select(func.count(ResearchRun.id)).where(ResearchRun.status == "Completed")) or 0
    )

    published_publications = (
        db.scalar(select(func.count(Publication.id)).where(Publication.status == "Published")) or 0
    )
    draft_publications = (
        db.scalar(select(func.count(Publication.id)).where(Publication.status == "Draft")) or 0
    )

    total_orders = db.scalar(select(func.count(Order.id))) or 0
    pending_orders = (
        db.scalar(select(func.count(Order.id)).where(Order.status == "Pending")) or 0
    )
    recorded_sales = db.scalar(
        select(func.coalesce(func.sum(Order.grand_total), 0)).where(Order.payment_status == "Paid")
    )
    if recorded_sales is None:
        recorded_sales = Decimal("0.00")

    return DashboardSummaryResponse(
        total_projects=total_projects,
        active_projects=active_projects,
        completed_projects=completed_projects,
        awaiting_review_projects=awaiting_review_projects,
        total_imported_documents=total_imported_documents,
        total_evidence_records=total_evidence_records,
        research_tasks_in_progress=research_tasks_in_progress,
        completed_research_reports=completed_research_reports,
        published_publications=published_publications,
        draft_publications=draft_publications,
        total_orders=total_orders,
        pending_orders=pending_orders,
        recorded_sales=Decimal(recorded_sales),
    )


def get_recent_activity(db: Session, limit: int = 15) -> list[ActivityItemResponse]:
    """Return recent audit log entries joined with actor names."""
    rows = db.execute(
        select(AuditLog, User.full_name)
        .outerjoin(User, AuditLog.user_id == User.id)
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
