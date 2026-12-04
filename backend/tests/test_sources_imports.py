import io
from pathlib import Path

from docx import Document as DocxDocument
from fastapi.testclient import TestClient

from app.core.config import get_settings
from app.models import User


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["csrf_token"]


def test_source_crud_and_project_linking(client: TestClient, admin_user: User) -> None:
    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    proj = client.post("/api/v1/projects", json={"title": "Municipal Budget Review"}, headers=headers).json()

    src_res = client.post(
        "/api/v1/sources",
        json={
            "name": "National Statistics Office Annual Report",
            "publisher": "NSO",
            "source_type": "official_government",
            "source_url": "https://example.org/nso-report",
            "publication_date": "2024-01-01",
            "permission_status": "Permitted",
            "permits_analysis": True,
            "permits_storage": True,
            "permits_quotation": True,
            "permits_redistribution": False,
            "project_ids": [proj["id"]],
        },
        headers=headers,
    )
    assert src_res.status_code == 201
    src = src_res.json()
    assert src["permits_redistribution"] is False
    assert proj["id"] in src["project_ids"]
    assert any("older than 12 months" in w for w in src["metadata_warnings"])

    patch_res = client.patch(
        f"/api/v1/sources/{src['id']}",
        json={"verification_status": "Verified"},
        headers=headers,
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["verification_status"] == "Verified"

    del_res = client.delete(f"/api/v1/sources/{src['id']}", headers=headers)
    assert del_res.status_code == 200


def test_document_upload_extraction_duplicate_and_download_auth(
    client: TestClient, admin_user: User, tmp_path: Path, monkeypatch
) -> None:
    monkeypatch.setenv("STORAGE_ROOT", str(tmp_path))
    get_settings.cache_clear()

    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    proj = client.post("/api/v1/projects", json={"title": "Doc Import Test"}, headers=headers).json()

    # Unsupported extension rejected
    bad_res = client.post(
        "/api/v1/imports/upload",
        files={"file": ("malware.exe", b"MZ...", "application/octet-stream")},
        headers=headers,
    )
    assert bad_res.status_code == 400

    # DOCX upload & real extraction
    docx_buf = io.BytesIO()
    d = DocxDocument()
    d.add_paragraph("Ward 4 reported seasonal drinking water shortages.")
    d.save(docx_buf)
    docx_bytes = docx_buf.getvalue()

    up1 = client.post(
        "/api/v1/imports/upload",
        data={"project_id": proj["id"]},
        files={
            "file": (
                "ward_report.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        headers=headers,
    )
    assert up1.status_code == 201
    doc1 = up1.json()
    assert doc1["status"] == "Processed"
    assert doc1["is_duplicate"] is False
    assert "Ward 4 reported seasonal drinking water shortages." in doc1["extracted_text"]

    # Duplicate file upload detected via SHA-256
    up2 = client.post(
        "/api/v1/imports/upload",
        data={"project_id": proj["id"]},
        files={
            "file": (
                "ward_report_copy.docx",
                docx_bytes,
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
        headers=headers,
    )
    assert up2.status_code == 201
    assert up2.json()["is_duplicate"] is True
    assert up2.json()["duplicate_of_id"] == doc1["id"]

    # Corrupted JSON fails extraction gracefully and can be retried
    bad_json = client.post(
        "/api/v1/imports/upload",
        data={"project_id": proj["id"]},
        files={"file": ("broken.json", b"{not valid json", "application/json")},
        headers=headers,
    )
    assert bad_json.status_code == 201
    assert bad_json.json()["status"] == "Failed"
    assert "Extraction failed" in bad_json.json()["error_message"]

    retry_res = client.post(f"/api/v1/imports/{bad_json.json()['id']}/retry", headers=headers)
    assert retry_res.status_code == 200
    assert retry_res.json()["status"] == "Failed"

    # Authenticated download works
    dl = client.get(f"/api/v1/imports/{doc1['id']}/download")
    assert dl.status_code == 200
    assert dl.content == docx_bytes

    # Unauthenticated download blocked
    client.post("/api/v1/auth/logout", headers=headers)
    assert client.get(f"/api/v1/imports/{doc1['id']}/download").status_code == 401
    get_settings.cache_clear()
