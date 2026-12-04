from datetime import date, timedelta

from fastapi.testclient import TestClient

from app.models import User
from app.services.project_service import calculate_default_evidence_period


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["csrf_token"]


def test_dynamic_12_month_evidence_period_calculation() -> None:
    start, end = calculate_default_evidence_period(date(2026, 12, 4))
    assert start == date(2025, 12, 4)
    assert end == date(2026, 12, 4)

    # Leap-year edge case: 2024-02-29 -> 2023-02-28
    leap_start, leap_end = calculate_default_evidence_period(date(2024, 2, 29))
    assert leap_start == date(2023, 2, 28)
    assert leap_end == date(2024, 2, 29)


def test_project_crud_comparative_geographies_and_workspace_entities(
    client: TestClient, admin_user: User
) -> None:
    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    g1 = client.post(
        "/api/v1/geographies",
        json={"name": "Palpa District", "entity_type": "district", "country_code": "NP"},
        headers=headers,
    ).json()
    g2 = client.post(
        "/api/v1/geographies",
        json={"name": "Rupandehi District", "entity_type": "district", "country_code": "NP"},
        headers=headers,
    ).json()

    today = date.today()
    expected_start, expected_end = calculate_default_evidence_period(today)

    create_res = client.post(
        "/api/v1/projects",
        json={
            "title": "Regional Water & Infrastructure Study",
            "description": "Comparative municipal governance review.",
            "research_methodology": "Mixed-method evidence synthesis",
            "target_audience": "Municipal Mayors",
            "intended_publication_type": "Geographic Governance Research Report",
            "geographies": [
                {"geographic_entity_id": g1["id"], "role": "primary"},
                {"geographic_entity_id": g2["id"], "role": "comparison"},
            ],
            "objectives": [{"title": "Assess water supply gaps", "priority": 1}],
            "questions": [
                {
                    "question_text": "Which wards face recurring dry-season water shortages?",
                    "topic": "Water Supply",
                    "priority": 1,
                }
            ],
            "topics": [{"name": "Water Supply"}, {"name": "Public Finance"}],
        },
        headers=headers,
    )
    assert create_res.status_code == 201
    proj = create_res.json()
    project_id = proj["id"]

    assert proj["status"] == "Draft"
    assert proj["is_comparative"] is True
    assert proj["is_custom_evidence_period"] is False
    assert proj["research_date"] == today.isoformat()
    assert proj["evidence_period_start"] == expected_start.isoformat()
    assert proj["evidence_period_end"] == expected_end.isoformat()
    assert len(proj["geographies"]) == 2
    assert len(proj["objectives"]) == 1
    assert len(proj["questions"]) == 1
    assert len(proj["topics"]) == 2

    # Update status and custom evidence period
    custom_start = (today - timedelta(days=730)).isoformat()
    patch_res = client.patch(
        f"/api/v1/projects/{project_id}",
        json={
            "status": "Ready for Research",
            "evidence_period_start": custom_start,
            "is_custom_evidence_period": True,
        },
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] == "Ready for Research"
    assert patch_res.json()["evidence_period_start"] == custom_start

    # Add another question & check activity history
    q2 = client.post(
        f"/api/v1/projects/{project_id}/questions",
        json={"question_text": "How have municipal capital budgets shifted?", "priority": 2},
        headers=headers,
    )
    assert q2.status_code == 201

    act_res = client.get(f"/api/v1/projects/{project_id}/activity")
    assert act_res.status_code == 200
    actions = [item["action"] for item in act_res.json()]
    assert "project.created" in actions
    assert "project.updated" in actions
    assert "project.question_added" in actions

    # Dashboard summary reflects real project count
    dash = client.get("/api/v1/dashboard/summary").json()
    assert dash["total_projects"] == 1
    assert dash["active_projects"] == 1

    # Delete project
    del_res = client.delete(f"/api/v1/projects/{project_id}", headers=headers)
    assert del_res.status_code == 200
    assert client.get(f"/api/v1/projects/{project_id}").status_code == 404
