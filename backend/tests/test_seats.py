from fastapi.testclient import TestClient


def test_get_flight_seats_returns_inventory(client: TestClient) -> None:
    flights = client.get("/api/v1/flights?origin=BLR&destination=DEL").json()
    flight_id = flights[0]["flight_id"]

    resp = client.get(f"/api/v1/flights/{flight_id}/seats")
    assert resp.status_code == 200
    seats = resp.json()
    assert len(seats) == 72
    assert all(s["status"] == "AVAILABLE" for s in seats)
    business = [s for s in seats if s["cabin_class"] == "BUSINESS"]
    economy = [s for s in seats if s["cabin_class"] == "ECONOMY"]
    assert len(business) == 12
    assert len(economy) == 60
    assert float(business[0]["fare"]) > float(economy[0]["fare"])
