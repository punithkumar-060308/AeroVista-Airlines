from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.airport import AirportResponse
from app.services.flight_service import FlightService

router = APIRouter(prefix="/airports", tags=["Airports"])


@router.get("", response_model=list[AirportResponse])
def list_airports(
    q: str | None = Query(default=None, description="Search by IATA code, city, or airport name"),
    db: Session = Depends(get_db),
) -> list[AirportResponse]:
    return FlightService(db).list_airports(query=q)
