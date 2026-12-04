from collections.abc import Generator
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.core.security import hash_password
from app.main import app
from app.models import (
    EvidenceRecord,
    ImportedDocument,
    Order,
    Publication,
    ResearchProject,
    ResearchRun,
    User,
)
from app.services.auth_service import login_rate_limiter


@pytest.fixture()
def db_session() -> Generator[Session, None, None]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    login_rate_limiter._attempts.clear()
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def admin_user(db_session: Session) -> User:
    user = User(
        email="admin@mgidss.local",
        full_name="Test Administrator",
        password_hash=hash_password("StrongPass123!"),
        role="admin",
        is_active=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def sample_dashboard_records(db_session: Session, admin_user: User) -> None:
    p1 = ResearchProject(title="Kathmandu Water Audit", status="Researching", created_by=admin_user.id)
    p2 = ResearchProject(title="Pokhara Mobility Review", status="Completed", created_by=admin_user.id)
    p3 = ResearchProject(title="Lalitpur Waste Plan", status="Awaiting Approval", created_by=admin_user.id)
    db_session.add_all([p1, p2, p3])
    db_session.flush()

    db_session.add(ImportedDocument(project_id=p1.id, filename="budget.csv", file_type="csv", status="Processed"))
    db_session.add(EvidenceRecord(project_id=p1.id, evidence_type="Officially reported statistic", review_status="Approved"))
    db_session.add(ResearchRun(project_id=p1.id, status="Running"))
    db_session.add(ResearchRun(project_id=p2.id, status="Completed"))
    db_session.add(Publication(project_id=p2.id, title="Pokhara Mobility Report", status="Published"))
    db_session.add(Publication(project_id=p1.id, title="Kathmandu Water Draft", status="Draft"))
    db_session.add(Order(order_number="ORD-001", status="Completed", payment_status="Paid", grand_total=Decimal("150.00")))
    db_session.add(Order(order_number="ORD-002", status="Pending", payment_status="Unpaid", grand_total=Decimal("75.00")))
    db_session.commit()
