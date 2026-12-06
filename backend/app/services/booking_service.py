from datetime import datetime, timedelta, timezone
from decimal import Decimal
import secrets
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import bad_request, conflict, forbidden, not_found
from app.models.booking import Booking
from app.models.cancellation import Cancellation
from app.models.passenger import Passenger
from app.models.payment import Payment
from app.models.ticket import Ticket
from app.repositories.booking_repo import BookingRepository
from app.repositories.flight_repo import FlightRepository
from app.schemas.booking import (
    BookingCancelRequest,
    BookingCreate,
    BookingResponse,
    CancellationResponse,
    PaymentResponse,
    PnrStatusResponse,
    PnrTicketStatus,
    SimulatedPaymentRequest,
    TicketResponse,
)
from app.services.eticket_service import build_eticket_pdf


class BookingService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.booking_repo = BookingRepository(db)
        self.flight_repo = FlightRepository(db)

    def create_booking(self, current_user: Passenger, payload: BookingCreate) -> BookingResponse:
        if len(payload.seats) > settings.MAX_PASSENGERS_PER_BOOKING:
            raise bad_request(
                "TOO_MANY_SEATS",
                f"Cannot book more than {settings.MAX_PASSENGERS_PER_BOOKING} seats in one reservation.",
            )

        seat_ids = [s.flight_seat_id for s in payload.seats]
        if len(seat_ids) != len(set(seat_ids)):
            raise bad_request("DUPLICATE_SEAT_SELECTION", "Duplicate seat IDs in booking request.")

        flight = self.flight_repo.get_flight(payload.flight_id)
        if flight is None:
            raise not_found("FLIGHT_NOT_FOUND", f"Flight {payload.flight_id} was not found.")

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        if flight.status not in ("SCHEDULED", "DELAYED"):
            raise bad_request("FLIGHT_NOT_BOOKABLE", f"Flight {flight.flight_number} is {flight.status} and cannot be booked.")
        if flight.departure_time <= now_utc:
            raise bad_request("FLIGHT_DEPARTED", "Cannot book a flight that has already departed.")

        try:
            # Lock requested flight_seat rows in deterministic order to prevent concurrent double-booking
            locked_seats = self.flight_repo.get_flight_seats_for_update(seat_ids)
            if len(locked_seats) != len(seat_ids):
                raise not_found("SEAT_NOT_FOUND", "One or more requested seats do not exist.")

            seat_map = {fs.flight_seat_id: fs for fs in locked_seats}
            for seat_id in seat_ids:
                fs = seat_map[seat_id]
                if fs.flight_id != payload.flight_id:
                    raise bad_request(
                        "SEAT_FLIGHT_MISMATCH",
                        f"Seat {seat_id} does not belong to flight {payload.flight_id}.",
                    )
                if fs.status != "AVAILABLE":
                    raise conflict(
                        "SEAT_UNAVAILABLE",
                        f"Seat {fs.seat.seat_number} is no longer available. Please refresh seat availability.",
                    )

            # Server-side fare calculation
            total_amount = sum((fs.fare for fs in locked_seats), Decimal("0.00")).quantize(Decimal("0.01"))

            if payload.simulate_payment_failure:
                raise bad_request(
                    "PAYMENT_FAILED",
                    "Simulated payment was declined. No seats were reserved.",
                )

            booking_ref = f"ARS-{secrets.token_hex(4).upper()}"
            booking = Booking(
                passenger_id=current_user.passenger_id,
                booking_reference=booking_ref,
                booking_date=now_utc,
                total_amount=total_amount,
                status="CONFIRMED",
            )
            self.booking_repo.create_booking(booking)

            tickets: list[Ticket] = []
            for item in payload.seats:
                fs = seat_map[item.flight_seat_id]
                fs.status = "BOOKED"
                tickets.append(
                    Ticket(
                        booking_id=booking.booking_id,
                        flight_id=flight.flight_id,
                        flight_seat_id=fs.flight_seat_id,
                        passenger_name=item.passenger_name.strip(),
                        ticket_number=f"TKT-{secrets.token_hex(5).upper()}",
                        fare=fs.fare,
                        status="ACTIVE",
                    )
                )
            self.booking_repo.add_tickets(tickets)

            payment = Payment(
                booking_id=booking.booking_id,
                amount=total_amount,
                payment_method=payload.payment_method,
                payment_status="SUCCESS",
                transaction_reference=f"SIM-TXN-{secrets.token_hex(6).upper()}",
                is_simulated=True,
                paid_at=now_utc,
            )
            self.booking_repo.add_payment(payment)

            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        created = self.booking_repo.get_by_id(booking.booking_id)
        assert created is not None
        return self._to_booking_response(created)

    def list_my_bookings(self, current_user: Passenger) -> list[BookingResponse]:
        bookings = self.booking_repo.list_by_passenger(current_user.passenger_id)
        return [self._to_booking_response(b) for b in bookings]

    def get_booking(self, current_user: Passenger, booking_id: int) -> BookingResponse:
        booking = self.booking_repo.get_by_id(booking_id)
        if booking is None:
            raise not_found("BOOKING_NOT_FOUND", f"Booking {booking_id} was not found.")
        if booking.passenger_id != current_user.passenger_id and current_user.role != "ADMIN":
            raise forbidden("You do not have permission to view this booking.")
        return self._to_booking_response(booking)

    def get_pnr_status(self, pnr: str) -> PnrStatusResponse:
        booking = self.booking_repo.get_by_reference(pnr)
        if booking is None:
            raise not_found("PNR_NOT_FOUND", f"No booking found for PNR '{pnr.upper()}'.")
        first_ticket = booking.tickets[0] if booking.tickets else None
        flight = first_ticket.flight if first_ticket else None
        return PnrStatusResponse(
            pnr=booking.booking_reference,
            booking_status=booking.status,
            booking_date=booking.booking_date,
            flight_number=flight.flight_number if flight else None,
            flight_status=flight.status if flight else None,
            origin_iata=flight.origin_airport.iata_code if flight and flight.origin_airport else None,
            destination_iata=flight.destination_airport.iata_code if flight and flight.destination_airport else None,
            departure_time=flight.departure_time if flight else None,
            arrival_time=flight.arrival_time if flight else None,
            tickets=[
                PnrTicketStatus(
                    ticket_number=t.ticket_number,
                    seat_number=t.flight_seat.seat.seat_number,
                    cabin_class=t.flight_seat.seat.cabin_class,
                    status=t.status,
                )
                for t in booking.tickets
            ],
        )

    def generate_eticket_pdf(self, current_user: Passenger, booking_id: int) -> tuple[str, bytes]:
        booking_resp = self.get_booking(current_user, booking_id)
        return booking_resp.booking_reference, build_eticket_pdf(booking_resp)

    def get_ticket(self, current_user: Passenger, ticket_id: int) -> TicketResponse:
        ticket = self.booking_repo.get_ticket_by_id(ticket_id)
        if ticket is None:
            raise not_found("TICKET_NOT_FOUND", f"Ticket {ticket_id} was not found.")
        if ticket.booking.passenger_id != current_user.passenger_id and current_user.role != "ADMIN":
            raise forbidden("You do not have permission to view this ticket.")
        return TicketResponse(
            ticket_id=ticket.ticket_id,
            flight_id=ticket.flight_id,
            flight_number=ticket.flight.flight_number,
            flight_seat_id=ticket.flight_seat_id,
            seat_number=ticket.flight_seat.seat.seat_number,
            cabin_class=ticket.flight_seat.seat.cabin_class,
            passenger_name=ticket.passenger_name,
            ticket_number=ticket.ticket_number,
            fare=ticket.fare,
            status=ticket.status,
        )

    def process_simulated_payment(
        self, current_user: Passenger, payload: SimulatedPaymentRequest
    ) -> PaymentResponse:
        booking = self.booking_repo.get_by_id(payload.booking_id)
        if booking is None:
            raise not_found("BOOKING_NOT_FOUND", f"Booking {payload.booking_id} was not found.")
        if booking.passenger_id != current_user.passenger_id and current_user.role != "ADMIN":
            raise forbidden("You do not have permission to pay for this booking.")
        if booking.status == "CANCELLED":
            raise bad_request("BOOKING_CANCELLED", "Cannot pay for a cancelled booking.")
        if booking.status == "CONFIRMED":
            raise conflict("ALREADY_PAID", "Booking is already confirmed and paid.")

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        try:
            payment = Payment(
                booking_id=booking.booking_id,
                amount=booking.total_amount,
                payment_method=payload.payment_method,
                payment_status="FAILED" if payload.simulate_failure else "SUCCESS",
                transaction_reference=f"SIM-TXN-{secrets.token_hex(6).upper()}",
                is_simulated=True,
                paid_at=None if payload.simulate_failure else now_utc,
            )
            self.booking_repo.add_payment(payment)
            if not payload.simulate_failure:
                booking.status = "CONFIRMED"
            self.db.commit()
            self.db.refresh(payment)
        except Exception:
            self.db.rollback()
            raise

        return PaymentResponse.model_validate(payment)

    def cancel_booking(
        self,
        current_user: Passenger,
        booking_id: int,
        payload: BookingCancelRequest,
    ) -> BookingResponse:
        booking = self.booking_repo.get_by_id(booking_id)
        if booking is None:
            raise not_found("BOOKING_NOT_FOUND", f"Booking {booking_id} was not found.")
        if booking.passenger_id != current_user.passenger_id and current_user.role != "ADMIN":
            raise forbidden("You do not have permission to cancel this booking.")
        if booking.status == "CANCELLED":
            raise conflict("ALREADY_CANCELLED", "This booking has already been cancelled.")
        if not booking.tickets:
            raise bad_request("NO_TICKETS", "Booking has no tickets to cancel.")

        flight = booking.tickets[0].flight
        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        cutoff = timedelta(hours=settings.CANCELLATION_CUTOFF_HOURS)

        if current_user.role != "ADMIN" and flight.status != "CANCELLED":
            if flight.departure_time - now_utc < cutoff:
                raise bad_request(
                    "CANCELLATION_WINDOW_EXPIRED",
                    f"Bookings can only be cancelled at least {settings.CANCELLATION_CUTOFF_HOURS} hours before departure.",
                )

        refund_pct = (
            Decimal("100")
            if (current_user.role == "ADMIN" or flight.status == "CANCELLED")
            else Decimal(str(settings.CANCELLATION_REFUND_PERCENT))
        )
        refund_amount = (booking.total_amount * refund_pct / Decimal("100")).quantize(Decimal("0.01"))

        try:
            # Insert Cancellation while booking.status is still CONFIRMED so MySQL
            # trg_cancellations_prevent_duplicate passes before updating booking.status.
            cancellation = Cancellation(
                booking_id=booking.booking_id,
                cancellation_date=now_utc,
                reason=payload.reason.strip(),
                refund_amount=refund_amount,
                status="PROCESSED",
            )
            self.booking_repo.add_cancellation(cancellation)

            booking.status = "CANCELLED"
            for ticket in booking.tickets:
                ticket.status = "CANCELLED"
                if flight.departure_time > now_utc:
                    ticket.flight_seat.status = "AVAILABLE"

            for payment in booking.payments:
                if payment.payment_status == "SUCCESS":
                    payment.payment_status = "REFUNDED"

            self.db.commit()
            self.db.expire_all()
        except Exception:
            self.db.rollback()
            raise

        updated = self.booking_repo.get_by_id(booking.booking_id)
        assert updated is not None
        return self._to_booking_response(updated)

    @staticmethod
    def _to_booking_response(booking: Booking) -> BookingResponse:
        first_ticket = booking.tickets[0] if booking.tickets else None
        flight = first_ticket.flight if first_ticket else None

        tickets = [
            TicketResponse(
                ticket_id=t.ticket_id,
                flight_id=t.flight_id,
                flight_number=t.flight.flight_number,
                flight_seat_id=t.flight_seat_id,
                seat_number=t.flight_seat.seat.seat_number,
                cabin_class=t.flight_seat.seat.cabin_class,
                passenger_name=t.passenger_name,
                ticket_number=t.ticket_number,
                fare=t.fare,
                status=t.status,
            )
            for t in booking.tickets
        ]

        return BookingResponse(
            booking_id=booking.booking_id,
            passenger_id=booking.passenger_id,
            booking_reference=booking.booking_reference,
            booking_date=booking.booking_date,
            total_amount=booking.total_amount,
            status=booking.status,
            flight_id=flight.flight_id if flight else None,
            flight_number=flight.flight_number if flight else None,
            origin_iata=flight.origin_airport.iata_code if flight and flight.origin_airport else None,
            destination_iata=flight.destination_airport.iata_code if flight and flight.destination_airport else None,
            departure_time=flight.departure_time if flight else None,
            arrival_time=flight.arrival_time if flight else None,
            tickets=tickets,
            payments=[PaymentResponse.model_validate(p) for p in booking.payments],
            cancellation=(
                CancellationResponse.model_validate(booking.cancellation)
                if booking.cancellation
                else None
            ),
        )
