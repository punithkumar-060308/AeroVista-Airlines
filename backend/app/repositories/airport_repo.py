from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.aircraft import Aircraft
from app.models.airline import Airline
from app.models.airport import Airport
from app.models.seat import Seat


class AirportRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_airports(self, query: str | None = None) -> list[Airport]:
        stmt = select(Airport).order_by(Airport.city, Airport.iata_code)
        if query:
            pattern = f"%{query.strip()}%"
            stmt = stmt.where(
                or_(
                    Airport.iata_code.ilike(pattern),
                    Airport.city.ilike(pattern),
                    Airport.name.ilike(pattern),
                )
            )
        return list(self.db.scalars(stmt).all())

    def get_airport(self, airport_id: int) -> Airport | None:
        return self.db.scalar(select(Airport).where(Airport.airport_id == airport_id))

    def get_airport_by_iata(self, iata_code: str) -> Airport | None:
        return self.db.scalar(
            select(Airport).where(Airport.iata_code == iata_code.upper())
        )

    def create_airport(self, airport: Airport) -> Airport:
        self.db.add(airport)
        self.db.flush()
        return airport

    def list_airlines(self) -> list[Airline]:
        return list(self.db.scalars(select(Airline).order_by(Airline.name)).all())

    def get_airline(self, airline_id: int) -> Airline | None:
        return self.db.scalar(select(Airline).where(Airline.airline_id == airline_id))

    def get_airline_by_code(self, code: str) -> Airline | None:
        return self.db.scalar(select(Airline).where(Airline.code == code.upper()))

    def create_airline(self, airline: Airline) -> Airline:
        self.db.add(airline)
        self.db.flush()
        return airline

    def list_aircraft(self) -> list[Aircraft]:
        return list(self.db.scalars(select(Aircraft).order_by(Aircraft.aircraft_id)).all())

    def get_aircraft(self, aircraft_id: int) -> Aircraft | None:
        return self.db.scalar(select(Aircraft).where(Aircraft.aircraft_id == aircraft_id))

    def create_aircraft_with_seats(self, aircraft: Aircraft, seats: list[Seat]) -> Aircraft:
        self.db.add(aircraft)
        self.db.flush()
        for seat in seats:
            seat.aircraft_id = aircraft.aircraft_id
        self.db.add_all(seats)
        self.db.flush()
        return aircraft
