from datetime import datetime
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Flight(Base):
    __tablename__ = "flights"
    __table_args__ = (
        CheckConstraint("origin_airport_id <> destination_airport_id", name="chk_flights_airports"),
        CheckConstraint("arrival_time > departure_time", name="chk_flights_times"),
        CheckConstraint("base_fare > 0", name="chk_flights_base_fare"),
        CheckConstraint(
            "status IN ('SCHEDULED', 'BOARDING', 'DEPARTED', 'ARRIVED', 'CANCELLED', 'DELAYED')",
            name="chk_flights_status",
        ),
        Index("idx_flights_search", "origin_airport_id", "destination_airport_id", "departure_time"),
    )

    flight_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    flight_number: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    airline_id: Mapped[int] = mapped_column(
        ForeignKey("airlines.airline_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    aircraft_id: Mapped[int] = mapped_column(
        ForeignKey("aircraft.aircraft_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
    )
    origin_airport_id: Mapped[int] = mapped_column(
        ForeignKey("airports.airport_id", ondelete="RESTRICT"),
        nullable=False,
    )
    destination_airport_id: Mapped[int] = mapped_column(
        ForeignKey("airports.airport_id", ondelete="RESTRICT"),
        nullable=False,
    )
    departure_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    arrival_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    base_fare: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="SCHEDULED")
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.now()
    )

    airline = relationship("Airline", back_populates="flights")
    aircraft = relationship("Aircraft", back_populates="flights")
    origin_airport = relationship(
        "Airport", foreign_keys=[origin_airport_id], back_populates="departing_flights"
    )
    destination_airport = relationship(
        "Airport", foreign_keys=[destination_airport_id], back_populates="arriving_flights"
    )
    flight_seats = relationship("FlightSeat", back_populates="flight")
    tickets = relationship("Ticket", back_populates="flight")
