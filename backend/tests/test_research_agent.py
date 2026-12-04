from datetime import date, timedelta

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import User
from app.research.agent import execute_research_run
from app.research.search_provider import BaseSearchProvider, SearchLead, SearchOutcome


class StubMixedSearchProvider(BaseSearchProvider):
    provider_name = "stub_test_provider"

    def __init__(self, today: date) -> None:
        self.today = today

    def search(self, query: str, max_results: int = 5) -> SearchOutcome:
        recent_date = self.today - timedelta(days=30)
        old_date = self.today - timedelta(days=800)
        return SearchOutcome(
            leads=[
                SearchLead(
                    title="Recent Tansen Water Supply Report",
                    url="https://example.org/tansen-water-recent",
                    snippet="Tansen Municipality water coverage reached 78% in 2026.",
                    publisher="Municipal Water Office",
                    source_type="official_government",
                    publication_date=recent_date,
                    provider_name=self.provider_name,
                ),
                SearchLead(
                    title="Recent Conflicting Water Survey",
                    url="https://example.org/tansen-water-survey",
                    snippet="Tansen Municipality survey indicates 62% coverage.",
                    publisher="Local NGO",
                    source_type="media",
                    publication_date=recent_date,
                    provider_name=self.provider_name,
                ),
                SearchLead(
                    title="Historical 2020 Tansen Water Archive",
                    url="https://example.org/tansen-water-old",
                    snippet="Tansen Municipality coverage was 50% in 2020.",
                    publisher="Archive",
                    source_type="academic",
                    publication_date=old_date,
                    provider_name=self.provider_name,
                ),
                SearchLead(
                    title="Unrelated City Report",
                    url="https://example.org/other-city",
                    snippet="Other City drainage budget increased.",
                    publisher="Other News",
                    source_type="media",
                    publication_date=None,
                    provider_name=self.provider_name,
                ),
                SearchLead(
                    title="Duplicate Recent Tansen Water Supply Report",
                    url="https://example.org/tansen-water-recent",
                    snippet="Tansen Municipality water coverage reached 78% in 2026.",
                    source_type="official_government",
                    publication_date=recent_date,
                    provider_name=self.provider_name,
                ),
            ],
            errors=["Simulated secondary search provider timeout."],
        )


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["csrf_token"]


def test_research_agent_12_month_rule_conflicts_mismatch_and_errors(
    client: TestClient, db_session: Session, admin_user: User
) -> None:
    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    geo = client.post(
        "/api/v1/geographies",
        json={"name": "Tansen Municipality", "entity_type": "municipality_city", "country_code": "NP"},
        headers=headers,
    ).json()
    proj = client.post(
        "/api/v1/projects",
        json={
            "title": "Tansen Water Governance Assessment",
            "geographies": [{"geographic_entity_id": geo["id"], "role": "primary"}],
            "questions": [{"question_text": "What is current water coverage?", "priority": 1}],
        },
        headers=headers,
    ).json()

    from uuid import UUID

    today = date.today()
    run = execute_research_run(
        db=db_session,
        project_id=UUID(proj["id"]),
        user=admin_user,
        providers_override=[StubMixedSearchProvider(today)],
    )

    assert run.status == "Completed"
    assert run.sources_discovered_count == 5
    assert run.sources_in_window_count >= 2
    assert run.sources_outdated_count == 1
    assert run.evidence_extracted_count == 4  # 1 duplicate skipped

    # Limitations include provider error, historical warning, and conflicting figures
    lim_text = " ".join(run.limitations_json or [])
    assert "timeout" in lim_text.lower()
    assert "historical" in lim_text.lower()
    assert "conflicting figures" in lim_text.lower()

    # Verify API endpoints for run sources, errors, and evidence approval
    sources_res = client.get(f"/api/v1/research-runs/{run.id}/sources")
    assert sources_res.status_code == 200
    assert len(sources_res.json()) == 5
    assert any(s["is_duplicate"] is True for s in sources_res.json())
    assert any(s["geographic_match"] is False for s in sources_res.json())

    errors_res = client.get(f"/api/v1/research-runs/{run.id}/errors")
    assert errors_res.status_code == 200
    assert len(errors_res.json()) == 1

    ev_list = client.get(f"/api/v1/evidence?project_id={proj['id']}").json()
    assert len(ev_list) == 4
    assert all(ev["verification_status"] == "Unverified" for ev in ev_list)
    assert any(ev["evidence_type"] == "Historical evidence" for ev in ev_list)

    # Approve first evidence & reject another
    approve_res = client.post(f"/api/v1/evidence/{ev_list[0]['id']}/approve", headers=headers)
    assert approve_res.status_code == 200
    assert approve_res.json()["review_status"] == "Approved"
    assert approve_res.json()["verification_status"] == "Verified"

    reject_res = client.post(f"/api/v1/evidence/{ev_list[1]['id']}/reject", headers=headers)
    assert reject_res.status_code == 200
    assert reject_res.json()["review_status"] == "Rejected"


def test_research_run_endpoint_and_ai_status(client: TestClient, admin_user: User) -> None:
    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    ai_status = client.get("/api/v1/research-runs/ai-status")
    assert ai_status.status_code == 200
    assert ai_status.json()["fallback_active"] is True

    proj = client.post(
        "/api/v1/projects",
        json={"title": "Empty Source Project"},
        headers=headers,
    ).json()

    run_res = client.post(
        "/api/v1/research-runs",
        json={"project_id": proj["id"], "enable_web_search": False},
        headers=headers,
    )
    assert run_res.status_code == 201
    run_data = run_res.json()
    assert run_data["status"] == "Completed"
    assert run_data["progress_percent"] == 100
    assert any("No accessible sources" in l for l in run_data["limitations_json"])
