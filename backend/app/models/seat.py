from sqlalchemy import CheckConstraint, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Seat(Base):
    __tablename__ = "seats"
    __table_args__ = (
        UniqueConstraint("aircraft_id", "seat_number", name="uq_seats_aircraft_number"),
        CheckConstraint("cabin_class IN ('ECONOMY', 'BUSINESS', 'FIRST')", name="chk_seats_cabin_class"),
    )

    seat_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    aircraft_id: Mapped[int] = mapped_column(
        ForeignKey("aircraft.aircraft_id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        index=True,
    )
    seat_number: Mapped[str] = mapped_column(String(10), nullable=False)
    cabin_class: Mapped[str] = mapped_column(String(20), nullable=False, default="ECONOMY")

    aircraft = relationship("Aircraft", back_populates="seats")
    flight_seats = relationship("FlightSeat", back_populates="seat")
