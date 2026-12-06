from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.booking import Booking
from app.models.cancellation import Cancellation
from app.models.flight import Flight
from app.models.flight_seat import FlightSeat
from app.models.payment import Payment
from app.models.ticket import Ticket


class BookingRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, booking_id: int) -> Booking | None:
        stmt = (
            select(Booking)
            .options(
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight_seat)
                .joinedload(FlightSeat.seat),
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight)
                .joinedload(Flight.origin_airport),
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight)
                .joinedload(Flight.destination_airport),
                joinedload(Booking.payments),
                joinedload(Booking.cancellation),
            )
            .where(Booking.booking_id == booking_id)
        )
        return self.db.scalar(stmt)

    def get_by_reference(self, booking_reference: str) -> Booking | None:
        stmt = (
            select(Booking)
            .options(
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight_seat)
                .joinedload(FlightSeat.seat),
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight)
                .joinedload(Flight.origin_airport),
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight)
                .joinedload(Flight.destination_airport),
                joinedload(Booking.payments),
                joinedload(Booking.cancellation),
            )
            .where(Booking.booking_reference == booking_reference.upper().strip())
        )
        return self.db.scalar(stmt)

    def list_by_passenger(self, passenger_id: int) -> list[Booking]:
        stmt = (
            select(Booking)
            .options(
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight_seat)
                .joinedload(FlightSeat.seat),
                joinedload(Booking.tickets).joinedload(Ticket.flight),
                joinedload(Booking.payments),
                joinedload(Booking.cancellation),
            )
            .where(Booking.passenger_id == passenger_id)
            .order_by(Booking.booking_date.desc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def list_all(self) -> list[Booking]:
        stmt = (
            select(Booking)
            .options(
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight_seat)
                .joinedload(FlightSeat.seat),
                joinedload(Booking.tickets).joinedload(Ticket.flight),
                joinedload(Booking.payments),
                joinedload(Booking.cancellation),
            )
            .order_by(Booking.booking_date.desc())
        )
        return list(self.db.scalars(stmt).unique().all())

    def get_ticket_by_id(self, ticket_id: int) -> Ticket | None:
        stmt = (
            select(Ticket)
            .options(
                joinedload(Ticket.booking),
                joinedload(Ticket.flight),
                joinedload(Ticket.flight_seat).joinedload(FlightSeat.seat),
            )
            .where(Ticket.ticket_id == ticket_id)
        )
        return self.db.scalar(stmt)

    def get_by_reference(self, booking_reference: str) -> Booking | None:
        stmt = (
            select(Booking)
            .options(
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight_seat)
                .joinedload(FlightSeat.seat),
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight)
                .joinedload(Flight.origin_airport),
                joinedload(Booking.tickets)
                .joinedload(Ticket.flight)
                .joinedload(Flight.destination_airport),
                joinedload(Booking.payments),
                joinedload(Booking.cancellation),
            )
            .where(Booking.booking_reference == booking_reference.upper().strip())
        )
        return self.db.scalar(stmt)

    def create_booking(self, booking: Booking) -> Booking:
        self.db.add(booking)
        self.db.flush()
        return booking

    def add_tickets(self, tickets: list[Ticket]) -> None:
        self.db.add_all(tickets)
        self.db.flush()

    def add_payment(self, payment: Payment) -> Payment:
        self.db.add(payment)
        self.db.flush()
        return payment

    def add_cancellation(self, cancellation: Cancellation) -> Cancellation:
        self.db.add(cancellation)
        self.db.flush()
        return cancellation
