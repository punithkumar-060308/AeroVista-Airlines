from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class AirportCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=150)
    iata_code: str = Field(..., min_length=3, max_length=3, pattern=r"^[A-Za-z]{3}$")
    city: str = Field(..., min_length=2, max_length=100)
    country: str = Field(..., min_length=2, max_length=100)


class AirportResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    airport_id: int
    name: str
    iata_code: str
    city: str
    country: str
    created_at: datetime


class AirlineCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    code: str = Field(..., min_length=2, max_length=10)


class AirlineResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    airline_id: int
    name: str
    code: str
    created_at: datetime


class AircraftCreate(BaseModel):
    airline_id: int
    model: str = Field(..., min_length=2, max_length=100)
    registration_no: str = Field(..., min_length=2, max_length=30)
    rows: int = Field(default=4, ge=1, le=50)
    seats_per_row: int = Field(default=6, ge=2, le=6)
    business_rows: int = Field(default=1, ge=0, le=10)


class AircraftResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    aircraft_id: int
    airline_id: int
    model: str
    registration_no: str
    total_seats: int
    created_at: datetime
