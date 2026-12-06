from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.airport import AirlineResponse, AirportResponse


class FlightSeatResponse(BaseModel):
    flight_seat_id: int
    flight_id: int
    seat_id: int
    seat_number: str
    cabin_class: str
    status: str
    fare: Decimal


class FlightCreate(BaseModel):
    flight_number: str = Field(..., min_length=2, max_length=20)
    airline_id: int
    aircraft_id: int
    origin_airport_id: int
    destination_airport_id: int
    departure_time: datetime
    arrival_time: datetime
    base_fare: Decimal = Field(..., gt=0)

    @model_validator(mode="after")
    def validate_flight_fields(self) -> "FlightCreate":
        if self.origin_airport_id == self.destination_airport_id:
            raise ValueError("Origin and destination airports must differ.")
        if self.arrival_time <= self.departure_time:
            raise ValueError("Arrival time must be after departure time.")
        return self


class FlightUpdate(BaseModel):
    departure_time: datetime | None = None
    arrival_time: datetime | None = None
    base_fare: Decimal | None = Field(default=None, gt=0)


class FlightStatusUpdate(BaseModel):
    status: Literal["SCHEDULED", "BOARDING", "DEPARTED", "ARRIVED", "CANCELLED", "DELAYED"]


class FlightResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    flight_id: int
    flight_number: str
    airline: AirlineResponse
    origin_airport: AirportResponse
    destination_airport: AirportResponse
    departure_time: datetime
    arrival_time: datetime
    base_fare: Decimal
    status: str
    available_seats: int
    duration_minutes: int
