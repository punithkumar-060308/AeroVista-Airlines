from datetime import datetime
from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class SeatPassengerInput(BaseModel):
    flight_seat_id: int
    passenger_name: str = Field(..., min_length=2, max_length=120)


class BookingCreate(BaseModel):
    flight_id: int
    seats: list[SeatPassengerInput] = Field(..., min_length=1, max_length=6)
    payment_method: Literal["SIMULATED_CARD", "SIMULATED_UPI", "SIMULATED_NETBANKING"] = "SIMULATED_CARD"
    simulate_payment_failure: bool = False


class BookingCancelRequest(BaseModel):
    reason: str = Field(default="Passenger requested cancellation", min_length=3, max_length=500)


class SimulatedPaymentRequest(BaseModel):
    booking_id: int
    payment_method: Literal["SIMULATED_CARD", "SIMULATED_UPI", "SIMULATED_NETBANKING"] = "SIMULATED_CARD"
    simulate_failure: bool = False


class TicketResponse(BaseModel):
    ticket_id: int
    flight_id: int
    flight_number: str
    flight_seat_id: int
    seat_number: str
    cabin_class: str
    passenger_name: str
    ticket_number: str
    fare: Decimal
    status: str


class PaymentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    payment_id: int
    booking_id: int
    amount: Decimal
    payment_method: str
    payment_status: str
    transaction_reference: str
    is_simulated: bool
    paid_at: datetime | None
    created_at: datetime


class CancellationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    cancellation_id: int
    booking_id: int
    cancellation_date: datetime
    reason: str
    refund_amount: Decimal
    status: str


class BookingResponse(BaseModel):
    booking_id: int
    passenger_id: int
    booking_reference: str
    booking_date: datetime
    total_amount: Decimal
    status: str
    flight_id: int | None = None
    flight_number: str | None = None
    origin_iata: str | None = None
    destination_iata: str | None = None
    departure_time: datetime | None = None
    arrival_time: datetime | None = None
    tickets: list[TicketResponse]
    payments: list[PaymentResponse]
    cancellation: CancellationResponse | None = None


class PnrTicketStatus(BaseModel):
    ticket_number: str
    seat_number: str
    cabin_class: str
    status: str


class PnrStatusResponse(BaseModel):
    pnr: str
    booking_status: str
    booking_date: datetime
    flight_number: str | None = None
    flight_status: str | None = None
    origin_iata: str | None = None
    destination_iata: str | None = None
    departure_time: datetime | None = None
    arrival_time: datetime | None = None
    tickets: list[PnrTicketStatus]
