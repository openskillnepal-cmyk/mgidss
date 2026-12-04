from fastapi.testclient import TestClient

from app.models import User


def test_login_me_and_logout_flow(client: TestClient, admin_user: User) -> None:
    unauth = client.get("/api/v1/auth/me")
    assert unauth.status_code == 401

    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": admin_user.email, "password": "StrongPass123!"},
    )
    assert login_res.status_code == 200
    data = login_res.json()
    assert data["user"]["email"] == admin_user.email
    assert "csrf_token" in data

    me_res = client.get("/api/v1/auth/me")
    assert me_res.status_code == 200
    assert me_res.json()["full_name"] == "Test Administrator"

    # Logout without CSRF header must fail
    bad_logout = client.post("/api/v1/auth/logout")
    assert bad_logout.status_code == 403

    # Logout with CSRF header succeeds
    good_logout = client.post(
        "/api/v1/auth/logout",
        headers={"X-CSRF-Token": data["csrf_token"]},
    )
    assert good_logout.status_code == 200

    after_logout = client.get("/api/v1/auth/me")
    assert after_logout.status_code == 401


def test_login_rate_limiting(client: TestClient, admin_user: User) -> None:
    for _ in range(5):
        res = client.post(
            "/api/v1/auth/login",
            json={"email": admin_user.email, "password": "WrongPassword!"},
        )
        assert res.status_code == 401

    blocked = client.post(
        "/api/v1/auth/login",
        json={"email": admin_user.email, "password": "StrongPass123!"},
    )
    assert blocked.status_code == 429
