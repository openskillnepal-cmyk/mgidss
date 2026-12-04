from pathlib import Path

from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.models import User


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["csrf_token"]


def test_dataset_upload_validation_duplicates_and_preview(
    client: TestClient, admin_user: User, tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path))
    get_settings.cache_clear()

    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    proj = client.post("/api/v1/projects", json={"title": "Service Gap Dataset"}, headers=headers).json()

    # CSV with 1 valid row, 1 duplicate row, 1 row missing required column value
    csv_data = (
        "ward,complaints\n"
        "Ward 1,14\n"
        "Ward 1,14\n"
        ",8\n"
    ).encode("utf-8")

    ds_res = client.post(
        "/api/v1/datasets/upload",
        data={
            "name": "Ward Complaints 2026",
            "project_id": proj["id"],
            "required_columns": "ward,complaints",
        },
        files={"file": ("complaints.csv", csv_data, "text/csv")},
        headers=headers,
    )
    assert ds_res.status_code == 201
    ds = ds_res.json()
    assert ds["status"] == "Partial"
    assert ds["row_count"] == 3
    assert ds["valid_row_count"] == 1
    assert ds["skipped_row_count"] == 1
    assert ds["rejected_row_count"] == 1
    assert len(ds["columns_json"]) == 2

    preview = client.get(f"/api/v1/datasets/{ds['id']}/preview")
    assert preview.status_code == 200
    assert len(preview.json()["preview_rows"]) == 2
    get_settings.cache_clear()


def test_evidence_traceability_duplicates_and_verification_safety(
    client: TestClient, admin_user: User
) -> None:
    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    geo = client.post(
        "/api/v1/geographies",
        json={"name": "Ward 5", "entity_type": "ward", "country_code": "NP"},
        headers=headers,
    ).json()
    proj = client.post("/api/v1/projects", json={"title": "Drainage Assessment"}, headers=headers).json()
    src = client.post(
        "/api/v1/sources",
        json={"name": "Municipal Drainage Audit", "source_type": "municipal_record"},
        headers=headers,
    ).json()

    ev1 = client.post(
        "/api/v1/evidence",
        json={
            "project_id": proj["id"],
            "source_id": src["id"],
            "title": "Blocked storm drains in Ward 5",
            "evidence_type": "Officially reported statistic",
            "extracted_content": "38% of storm drains in Ward 5 were blocked prior to monsoon.",
            "supporting_reference": "Page 12, Table 3",
            "publication_date": "2026-08-10",
            "confidence_level": "High",
            "geographic_entity_ids": [geo["id"]],
        },
        headers=headers,
    )
    assert ev1.status_code == 201
    ev1_data = ev1.json()
    # Must never auto-upgrade to Verified
    assert ev1_data["verification_status"] == "Unverified"
    assert ev1_data["review_status"] == "Pending"
    assert ev1_data["is_potential_duplicate"] is False
    assert geo["id"] in ev1_data["geographic_entity_ids"]

    # Duplicate content flagged
    ev2 = client.post(
        "/api/v1/evidence",
        json={
            "project_id": proj["id"],
            "source_id": src["id"],
            "title": "Duplicate drainage note",
            "evidence_type": "Officially reported statistic",
            "extracted_content": "  38% of storm drains in Ward 5 were blocked prior to monsoon. ",
        },
        headers=headers,
    )
    assert ev2.status_code == 201
    assert ev2.json()["is_potential_duplicate"] is True

    # Dashboard reflects real evidence count
    dash = client.get("/api/v1/dashboard/summary").json()
    assert dash["total_evidence_records"] == 2
