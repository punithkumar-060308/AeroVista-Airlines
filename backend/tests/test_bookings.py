from fastapi.testclient import TestClient

from tests.conftest import get_auth_headers


def test_create_booking_and_prevent_double_booking(client: TestClient) -> None:
    headers = get_auth_headers(client, "passenger@aerovista.example", "Passenger@123")
    flight = client.get("/api/v1/flights?origin=BLR&destination=DEL").json()[0]
    seats = client.get(f"/api/v1/flights/{flight['flight_id']}/seats").json()
    target_seat = seats[0]

    resp = client.post(
        "/api/v1/bookings",
        headers=headers,
        json={
            "flight_id": flight["flight_id"],
            "seats": [
                {"flight_seat_id": target_seat["flight_seat_id"], "passenger_name": "Aarav Sharma"}
            ],
            "payment_method": "SIMULATED_CARD",
        },
    )
    assert resp.status_code == 201
    booking = resp.json()
    assert booking["status"] == "CONFIRMED"
    assert booking["booking_reference"].startswith("ARS-")
    assert len(booking["tickets"]) == 1
    assert float(booking["total_amount"]) == float(target_seat["fare"])
    assert booking["payments"][0]["is_simulated"] is True

    # Second booking attempt on the same seat must fail with 409 Conflict
    conflict_resp = client.post(
        "/api/v1/bookings",
        headers=headers,
        json={
            "flight_id": flight["flight_id"],
            "seats": [
                {"flight_seat_id": target_seat["flight_seat_id"], "passenger_name": "Second User"}
            ],
            "payment_method": "SIMULATED_UPI",
        },
    )
    assert conflict_resp.status_code == 409
    assert conflict_resp.json()["detail"]["code"] == "SEAT_UNAVAILABLE"


def test_simulated_payment_failure_rolls_back_seat(client: TestClient) -> None:
    headers = get_auth_headers(client, "passenger@aerovista.example", "Passenger@123")
    flight = client.get("/api/v1/flights?origin=BLR&destination=DEL").json()[0]
    seats = client.get(f"/api/v1/flights/{flight['flight_id']}/seats").json()
    target_seat = seats[1]

    fail_resp = client.post(
        "/api/v1/bookings",
        headers=headers,
        json={
            "flight_id": flight["flight_id"],
            "seats": [
                {"flight_seat_id": target_seat["flight_seat_id"], "passenger_name": "Aarav Sharma"}
            ],
            "payment_method": "SIMULATED_CARD",
            "simulate_payment_failure": True,
        },
    )
    assert fail_resp.status_code == 400
    assert fail_resp.json()["detail"]["code"] == "PAYMENT_FAILED"

    # Seat must still be AVAILABLE
    refreshed_seats = client.get(f"/api/v1/flights/{flight['flight_id']}/seats").json()
    seat_after = next(s for s in refreshed_seats if s["flight_seat_id"] == target_seat["flight_seat_id"])
    assert seat_after["status"] == "AVAILABLE"


def test_seat_from_different_flight_rejected(client: TestClient) -> None:
    headers = get_auth_headers(client, "passenger@aerovista.example", "Passenger@123")
    flights = client.get("/api/v1/flights").json()
    flight_a = flights[0]
    flight_b = flights[1]
    seats_b = client.get(f"/api/v1/flights/{flight_b['flight_id']}/seats").json()

    resp = client.post(
        "/api/v1/bookings",
        headers=headers,
        json={
            "flight_id": flight_a["flight_id"],
            "seats": [
                {"flight_seat_id": seats_b[0]["flight_seat_id"], "passenger_name": "Aarav Sharma"}
            ],
        },
    )
    assert resp.status_code == 400
    assert resp.json()["detail"]["code"] == "SEAT_FLIGHT_MISMATCH"


def test_passenger_cannot_access_other_passengers_booking(client: TestClient) -> None:
    # Passenger 1 creates booking
    p1_headers = get_auth_headers(client, "passenger@aerovista.example", "Passenger@123")
    flight = client.get("/api/v1/flights").json()[0]
    seats = client.get(f"/api/v1/flights/{flight['flight_id']}/seats").json()
    booking = client.post(
        "/api/v1/bookings",
        headers=p1_headers,
        json={
            "flight_id": flight["flight_id"],
            "seats": [{"flight_seat_id": seats[2]["flight_seat_id"], "passenger_name": "Aarav"}],
        },
    ).json()

    # Register Passenger 2
    p2_resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Other User", "email": "other@example.com", "password": "Password123!"},
    )
    p2_headers = {"Authorization": f"Bearer {p2_resp.json()['access_token']}"}

    forbidden_resp = client.get(f"/api/v1/bookings/{booking['booking_id']}", headers=p2_headers)
    assert forbidden_resp.status_code == 403


def test_pnr_status_and_eticket_pdf(client: TestClient) -> None:
    headers = get_auth_headers(client, "passenger@aerovista.example", "Passenger@123")
    flight = client.get("/api/v1/flights").json()[0]
    seats = client.get(f"/api/v1/flights/{flight['flight_id']}/seats").json()
    booking = client.post(
        "/api/v1/bookings",
        headers=headers,
        json={
            "flight_id": flight["flight_id"],
            "seats": [{"flight_seat_id": seats[5]["flight_seat_id"], "passenger_name": "Aarav Sharma"}],
        },
    ).json()

    pnr_resp = client.get(f"/api/v1/bookings/pnr/{booking['booking_reference']}")
    assert pnr_resp.status_code == 200
    pnr_data = pnr_resp.json()
    assert pnr_data["pnr"] == booking["booking_reference"]
    assert pnr_data["booking_status"] == "CONFIRMED"
    assert pnr_data["tickets"][0]["status"] == "ACTIVE"

    pdf_resp = client.get(f"/api/v1/bookings/{booking['booking_id']}/eticket.pdf", headers=headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.headers["content-type"] == "application/pdf"
    assert pdf_resp.content.startswith(b"%PDF")
