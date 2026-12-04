from fastapi.testclient import TestClient

from app.models import User


def _login(client: TestClient, email: str, password: str) -> str:
    res = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200
    return res.json()["csrf_token"]


def test_hierarchical_geography_and_custom_area(client: TestClient, admin_user: User) -> None:
    csrf = _login(client, admin_user.email, "StrongPass123!")
    headers = {"X-CSRF-Token": csrf}

    # Create Country -> Province -> Municipality -> Ward
    country = client.post(
        "/api/v1/geographies",
        json={"name": "Kenya", "entity_type": "country", "country_code": "KE", "code": "KE"},
        headers=headers,
    )
    assert country.status_code == 201
    country_id = country.json()["id"]

    county = client.post(
        "/api/v1/geographies",
        json={
            "name": "Nairobi County",
            "entity_type": "province_state",
            "country_code": "KE",
            "parent_id": country_id,
        },
        headers=headers,
    )
    assert county.status_code == 201
    county_id = county.json()["id"]

    city = client.post(
        "/api/v1/geographies",
        json={
            "name": "Nairobi City",
            "entity_type": "municipality_city",
            "country_code": "KE",
            "parent_id": county_id,
        },
        headers=headers,
    )
    assert city.status_code == 201
    city_id = city.json()["id"]

    # Children lookup
    children = client.get(f"/api/v1/geographies/{country_id}/children")
    assert children.status_code == 200
    assert len(children.json()) == 1
    assert children.json()[0]["name"] == "Nairobi County"

    # Custom area + GeoJSON boundary
    custom = client.post(
        "/api/v1/geographies",
        json={
            "name": "Eastlands Transit Corridor",
            "entity_type": "custom_area",
            "country_code": "KE",
            "is_custom": True,
        },
        headers=headers,
    )
    assert custom.status_code == 201
    custom_id = custom.json()["id"]
    assert custom.json()["is_custom"] is True

    boundary = client.post(
        f"/api/v1/geographies/{city_id}/boundaries",
        json={
            "boundary_geojson": {
                "type": "Polygon",
                "coordinates": [[[36.7, -1.3], [36.9, -1.3], [36.9, -1.2], [36.7, -1.2], [36.7, -1.3]]],
            },
            "centroid_lat": -1.286389,
            "centroid_lon": 36.817223,
            "source_name": "Open Data Boundary",
        },
        headers=headers,
    )
    assert boundary.status_code == 201
    assert boundary.json()["source_name"] == "Open Data Boundary"

    rel = client.post(
        "/api/v1/geographies/relationships",
        json={
            "parent_entity_id": city_id,
            "child_entity_id": custom_id,
            "relationship_type": "overlaps",
        },
        headers=headers,
    )
    assert rel.status_code == 201
