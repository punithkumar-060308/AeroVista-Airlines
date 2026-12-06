from datetime import datetime
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Ticket(Base):
    __tablename__ = "tickets"
    __table_args__ = (
        CheckConstraint("fare > 0", name="chk_tickets_fare"),
        CheckConstraint("status IN ('ACTIVE', 'CANCELLED')", name="chk_tickets_status"),
    )

    ticket_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    booking_id: Mapped[int] = mapped_column(
        ForeignKey("bookings.booking_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    flight_id: Mapped[int] = mapped_column(
        ForeignKey("flights.flight_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    flight_seat_id: Mapped[int] = mapped_column(
        ForeignKey("flight_seats.flight_seat_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    passenger_name: Mapped[str] = mapped_column(String(120), nullable=False)
    ticket_number: Mapped[str] = mapped_column(String(30), nullable=False, unique=True)
    fare: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="ACTIVE")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    booking = relationship("Booking", back_populates="tickets")
    flight = relationship("Flight", back_populates="tickets")
    flight_seat = relationship("FlightSeat", back_populates="tickets")
