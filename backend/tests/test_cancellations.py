from fastapi.testclient import TestClient

from tests.conftest import get_auth_headers


def test_cancel_booking_releases_seat_and_calculates_refund(client: TestClient) -> None:
    headers = get_auth_headers(client, "passenger@aerovista.example", "Passenger@123")
    flight = client.get("/api/v1/flights?origin=BLR&destination=DEL").json()[0]
    seats = client.get(f"/api/v1/flights/{flight['flight_id']}/seats").json()
    target_seat = seats[4]

    booking = client.post(
        "/api/v1/bookings",
        headers=headers,
        json={
            "flight_id": flight["flight_id"],
            "seats": [{"flight_seat_id": target_seat["flight_seat_id"], "passenger_name": "Aarav"}],
        },
    ).json()

    cancel_resp = client.post(
        f"/api/v1/bookings/{booking['booking_id']}/cancel",
        headers=headers,
        json={"reason": "Change of travel plans"},
    )
    assert cancel_resp.status_code == 200
    cancelled = cancel_resp.json()
    assert cancelled["status"] == "CANCELLED"
    assert cancelled["tickets"][0]["status"] == "CANCELLED"
    assert cancelled["payments"][0]["payment_status"] == "REFUNDED"
    expected_refund = round(float(booking["total_amount"]) * 0.80, 2)
    assert float(cancelled["cancellation"]["refund_amount"]) == expected_refund

    # Seat is released back to AVAILABLE
    seats_after = client.get(f"/api/v1/flights/{flight['flight_id']}/seats").json()
    seat_after = next(s for s in seats_after if s["flight_seat_id"] == target_seat["flight_seat_id"])
    assert seat_after["status"] == "AVAILABLE"

    # Duplicate cancellation rejected
    dup_resp = client.post(
        f"/api/v1/bookings/{booking['booking_id']}/cancel",
        headers=headers,
        json={"reason": "Duplicate"},
    )
    assert dup_resp.status_code == 409
