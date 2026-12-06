from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.db.session import get_db
from app.models.passenger import Passenger
from app.schemas.airport import (
    AircraftCreate,
    AircraftResponse,
    AirlineCreate,
    AirlineResponse,
    AirportCreate,
    AirportResponse,
)
from app.schemas.booking import BookingResponse
from app.schemas.flight import FlightCreate, FlightResponse, FlightStatusUpdate, FlightUpdate
from app.services.admin_service import AdminService
from app.services.live_flight_service import LiveFlightService

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/airlines", response_model=list[AirlineResponse])
def list_airlines(
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[AirlineResponse]:
    return AdminService(db).list_airlines()


@router.post("/airlines", response_model=AirlineResponse, status_code=status.HTTP_201_CREATED)
def create_airline(
    payload: AirlineCreate,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AirlineResponse:
    return AdminService(db).create_airline(payload)


@router.post("/airports", response_model=AirportResponse, status_code=status.HTTP_201_CREATED)
def create_airport(
    payload: AirportCreate,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AirportResponse:
    return AdminService(db).create_airport(payload)


@router.get("/aircraft", response_model=list[AircraftResponse])
def list_aircraft(
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[AircraftResponse]:
    return AdminService(db).list_aircraft()


@router.post("/aircraft", response_model=AircraftResponse, status_code=status.HTTP_201_CREATED)
def create_aircraft(
    payload: AircraftCreate,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> AircraftResponse:
    return AdminService(db).create_aircraft(payload)


@router.get("/flights", response_model=list[FlightResponse])
def list_all_flights(
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[FlightResponse]:
    return AdminService(db).list_all_flights()


@router.post("/flights", response_model=FlightResponse, status_code=status.HTTP_201_CREATED)
def create_flight(
    payload: FlightCreate,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> FlightResponse:
    return AdminService(db).create_flight(payload)


@router.patch("/flights/{flight_id}", response_model=FlightResponse)
def update_flight(
    flight_id: int,
    payload: FlightUpdate,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> FlightResponse:
    return AdminService(db).update_flight(flight_id, payload)


@router.patch("/flights/{flight_id}/status", response_model=FlightResponse)
def update_flight_status(
    flight_id: int,
    payload: FlightStatusUpdate,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> FlightResponse:
    return AdminService(db).update_flight_status(flight_id, payload)


@router.get("/bookings", response_model=list[BookingResponse])
def list_all_bookings(
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[BookingResponse]:
    return AdminService(db).list_all_bookings()


@router.post("/flights/generate-ai", response_model=list[FlightResponse], status_code=status.HTTP_201_CREATED)
def generate_ai_flights(
    count: int = 8,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[FlightResponse]:
    return AdminService(db).generate_flights_with_gemini(count=min(max(count, 1), 20))


@router.post("/flights/sync-live", response_model=list[FlightResponse], status_code=status.HTTP_201_CREATED)
def sync_live_flights(
    limit: int = 6,
    _: Passenger = Depends(require_admin),
    db: Session = Depends(get_db),
) -> list[FlightResponse]:
    return LiveFlightService(db).sync_live_flights(limit=min(max(limit, 1), 15))
