from datetime import date, datetime, time, timedelta
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.airport import Airport
from app.models.flight import Flight
from app.models.flight_seat import FlightSeat
from app.models.seat import Seat


class FlightRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_flight(self, flight_id: int) -> Flight | None:
        stmt = (
            select(Flight)
            .options(
                joinedload(Flight.airline),
                joinedload(Flight.origin_airport),
                joinedload(Flight.destination_airport),
            )
            .where(Flight.flight_id == flight_id)
        )
        return self.db.scalar(stmt)

    def list_all_flights(self) -> list[Flight]:
        stmt = (
            select(Flight)
            .options(
                joinedload(Flight.airline),
                joinedload(Flight.origin_airport),
                joinedload(Flight.destination_airport),
            )
            .order_by(Flight.departure_time.asc())
        )
        return list(self.db.scalars(stmt).all())

    def search_flights(
        self,
        origin_iata: str | None = None,
        destination_iata: str | None = None,
        travel_date: date | None = None,
        now_utc: datetime | None = None,
    ) -> list[Flight]:
        stmt = (
            select(Flight)
            .options(
                joinedload(Flight.airline),
                joinedload(Flight.origin_airport),
                joinedload(Flight.destination_airport),
            )
            .where(Flight.status.in_(["SCHEDULED", "DELAYED"]))
        )
        if now_utc is not None:
            stmt = stmt.where(Flight.departure_time > now_utc)
        if origin_iata:
            orig_subq = select(Airport.airport_id).where(
                Airport.iata_code == origin_iata.upper()
            )
            stmt = stmt.where(Flight.origin_airport_id.in_(orig_subq))
        if destination_iata:
            dest_subq = select(Airport.airport_id).where(
                Airport.iata_code == destination_iata.upper()
            )
            stmt = stmt.where(Flight.destination_airport_id.in_(dest_subq))
        if travel_date:
            start_dt = datetime.combine(travel_date, time.min)
            end_dt = start_dt + timedelta(days=1)
            stmt = stmt.where(
                Flight.departure_time >= start_dt,
                Flight.departure_time < end_dt,
            )

        stmt = stmt.order_by(Flight.departure_time.asc())
        return list(self.db.scalars(stmt).all())

    def count_available_seats(self, flight_id: int, cabin_class: str | None = None) -> int:
        stmt = select(func.count(FlightSeat.flight_seat_id)).where(
            FlightSeat.flight_id == flight_id,
            FlightSeat.status == "AVAILABLE",
        )
        if cabin_class:
            stmt = stmt.join(Seat, FlightSeat.seat_id == Seat.seat_id).where(
                Seat.cabin_class == cabin_class.upper()
            )
        return int(self.db.scalar(stmt) or 0)

    def get_flight_seats(self, flight_id: int) -> list[FlightSeat]:
        stmt = (
            select(FlightSeat)
            .options(joinedload(FlightSeat.seat))
            .where(FlightSeat.flight_id == flight_id)
            .order_by(FlightSeat.flight_seat_id.asc())
        )
        return list(self.db.scalars(stmt).all())

    def get_flight_seats_for_update(self, flight_seat_ids: list[int]) -> list[FlightSeat]:
        stmt = (
            select(FlightSeat)
            .options(joinedload(FlightSeat.seat))
            .where(FlightSeat.flight_seat_id.in_(sorted(flight_seat_ids)))
            .order_by(FlightSeat.flight_seat_id.asc())
            .with_for_update()
        )
        return list(self.db.scalars(stmt).all())

    def get_seats_by_aircraft(self, aircraft_id: int) -> list[Seat]:
        return list(
            self.db.scalars(
                select(Seat).where(Seat.aircraft_id == aircraft_id).order_by(Seat.seat_id)
            ).all()
        )

    def create_flight_with_inventory(
        self, flight: Flight, flight_seats: list[FlightSeat]
    ) -> Flight:
        self.db.add(flight)
        self.db.flush()
        for fs in flight_seats:
            fs.flight_id = flight.flight_id
        self.db.add_all(flight_seats)
        self.db.flush()
        return flight
