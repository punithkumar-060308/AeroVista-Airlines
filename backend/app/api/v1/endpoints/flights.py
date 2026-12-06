from datetime import date
from typing import Literal
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.flight import FlightResponse, FlightSeatResponse
from app.services.flight_service import FlightService
from app.services.live_flight_service import LiveFlightService

router = APIRouter(prefix="/flights", tags=["Flights"])


@router.get("/live-radar")
def get_live_radar(
    limit: int = Query(default=10, ge=1, le=30),
    origin: str | None = Query(default=None, min_length=3, max_length=3),
    destination: str | None = Query(default=None, min_length=3, max_length=3),
    db: Session = Depends(get_db),
) -> dict:
    return LiveFlightService(db).get_live_radar(
        limit=limit, origin=origin, destination=destination
    )


@router.get("", response_model=list[FlightResponse])
def search_flights(
    origin: str | None = Query(default=None, min_length=3, max_length=3),
    destination: str | None = Query(default=None, min_length=3, max_length=3),
    travel_date: date | None = Query(default=None),
    passengers: int = Query(default=1, ge=1, le=6),
    cabin_class: Literal["ECONOMY", "BUSINESS", "FIRST"] | None = Query(default=None),
    sort_by: Literal["departure", "fare", "duration"] = Query(default="departure"),
    db: Session = Depends(get_db),
) -> list[FlightResponse]:
    return FlightService(db).search_flights(
        origin=origin,
        destination=destination,
        travel_date=travel_date,
        passengers=passengers,
        cabin_class=cabin_class,
        sort_by=sort_by,
    )


@router.get("/{flight_id}", response_model=FlightResponse)
def get_flight(flight_id: int, db: Session = Depends(get_db)) -> FlightResponse:
    return FlightService(db).get_flight(flight_id)


@router.get("/{flight_id}/seats", response_model=list[FlightSeatResponse])
def get_flight_seats(flight_id: int, db: Session = Depends(get_db)) -> list[FlightSeatResponse]:
    return FlightService(db).get_flight_seats(flight_id)
