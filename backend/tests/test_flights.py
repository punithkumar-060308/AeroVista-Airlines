from fastapi.testclient import TestClient


def test_list_airports(client: TestClient) -> None:
    resp = client.get("/api/v1/airports")
    assert resp.status_code == 200
    codes = {a["iata_code"] for a in resp.json()}
    assert {"BLR", "DEL", "BOM"}.issubset(codes)


def test_search_flights_returns_matching_active_flights(client: TestClient) -> None:
    resp = client.get("/api/v1/flights?origin=BLR&destination=DEL&passengers=2")
    assert resp.status_code == 200
    flights = resp.json()
    assert len(flights) >= 2
    for f in flights:
        assert f["origin_airport"]["iata_code"] == "BLR"
        assert f["destination_airport"]["iata_code"] == "DEL"
        assert f["available_seats"] >= 2


def test_search_flights_rejects_same_origin_and_destination(client: TestClient) -> None:
    resp = client.get("/api/v1/flights?origin=BLR&destination=BLR")
    assert resp.status_code == 400
    assert resp.json()["detail"]["code"] == "SAME_ORIGIN_DESTINATION"


def test_get_flight_details_not_found(client: TestClient) -> None:
    resp = client.get("/api/v1/flights/99999")
    assert resp.status_code == 404
