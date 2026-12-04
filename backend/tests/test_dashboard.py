from fastapi.testclient import TestClient

from app.models import User


def test_dashboard_requires_authentication(client: TestClient) -> None:
    assert client.get("/api/v1/dashboard/summary").status_code == 401
    assert client.get("/api/v1/dashboard/activity").status_code == 401


def test_dashboard_summary_returns_real_database_counts(
    client: TestClient,
    admin_user: User,
    sample_dashboard_records: None,
) -> None:
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": admin_user.email, "password": "StrongPass123!"},
    )
    assert login_res.status_code == 200

    summary_res = client.get("/api/v1/dashboard/summary")
    assert summary_res.status_code == 200
    summary = summary_res.json()

    assert summary["total_projects"] == 3
    assert summary["active_projects"] == 1
    assert summary["completed_projects"] == 1
    assert summary["awaiting_review_projects"] == 1
    assert summary["total_imported_documents"] == 1
    assert summary["total_evidence_records"] == 1
    assert summary["research_tasks_in_progress"] == 1
    assert summary["completed_research_reports"] == 1
    assert summary["published_publications"] == 1
    assert summary["draft_publications"] == 1
    assert summary["total_orders"] == 2
    assert summary["pending_orders"] == 1
    assert float(summary["recorded_sales"]) == 150.00

    activity_res = client.get("/api/v1/dashboard/activity")
    assert activity_res.status_code == 200
    activities = activity_res.json()
    assert len(activities) >= 1
    assert activities[0]["action"] == "auth.login_succeeded"
