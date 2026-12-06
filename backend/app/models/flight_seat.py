from decimal import Decimal
from sqlalchemy import CheckConstraint, ForeignKey, Index, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class FlightSeat(Base):
    __tablename__ = "flight_seats"
    __table_args__ = (
        UniqueConstraint("flight_id", "seat_id", name="uq_flight_seats_flight_seat"),
        CheckConstraint("status IN ('AVAILABLE', 'BOOKED')", name="chk_flight_seats_status"),
        CheckConstraint("fare > 0", name="chk_flight_seats_fare"),
        Index("idx_flight_seats_flight_status", "flight_id", "status"),
    )

    flight_seat_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    flight_id: Mapped[int] = mapped_column(
        ForeignKey("flights.flight_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    seat_id: Mapped[int] = mapped_column(
        ForeignKey("seats.seat_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="AVAILABLE")
    fare: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)

    flight = relationship("Flight", back_populates="flight_seats")
    seat = relationship("Seat", back_populates="flight_seats")
    tickets = relationship("Ticket", back_populates="flight_seat")
