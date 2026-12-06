from fastapi.testclient import TestClient

from tests.conftest import get_auth_headers


def test_register_and_login_success(client: TestClient) -> None:
    reg_resp = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Priya Nair",
            "email": "priya@example.com",
            "phone": "+91-9876543210",
            "password": "StrongPassword1!",
        },
    )
    assert reg_resp.status_code == 201
    data = reg_resp.json()
    assert data["user"]["email"] == "priya@example.com"
    assert data["user"]["role"] == "PASSENGER"
    assert "access_token" in data

    me_resp = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {data['access_token']}"},
    )
    assert me_resp.status_code == 200
    assert me_resp.json()["name"] == "Priya Nair"


def test_duplicate_email_rejected(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/auth/register",
        json={
            "name": "Duplicate User",
            "email": "passenger@aerovista.example",
            "password": "StrongPassword1!",
        },
    )
    assert resp.status_code == 409
    assert resp.json()["detail"]["code"] == "EMAIL_EXISTS"


def test_invalid_login_rejected(client: TestClient) -> None:
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "passenger@aerovista.example", "password": "WrongPassword"},
    )
    assert resp.status_code == 401


def test_passenger_cannot_access_admin_endpoint(client: TestClient) -> None:
    headers = get_auth_headers(client, "passenger@aerovista.example", "Passenger@123")
    resp = client.get("/api/v1/admin/flights", headers=headers)
    assert resp.status_code == 403


def test_admin_can_access_admin_endpoint(client: TestClient) -> None:
    headers = get_auth_headers(client, "admin@aerovista.example", "Admin@123")
    resp = client.get("/api/v1/admin/flights", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) >= 4
