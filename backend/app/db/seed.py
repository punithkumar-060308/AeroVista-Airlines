from datetime import datetime, timedelta, timezone
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import hash_password
from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models import (
    Aircraft,
    Airline,
    Airport,
    Flight,
    FlightSeat,
    Passenger,
    Seat,
)


def seed_database(db: Session) -> None:
    """Populate idempotent development seed data."""
    if db.scalar(select(Airline).limit(1)) is None:
        airlines = [
            Airline(name="AeroVista Airways", code="AV"),
            Airline(name="SkyLine Express", code="SL"),
            Airline(name="Horizon Jet", code="HJ"),
        ]
        db.add_all(airlines)
        db.flush()

        airports = [
            Airport(name="Kempegowda International Airport", iata_code="BLR", city="Bengaluru", country="India"),
            Airport(name="Indira Gandhi International Airport", iata_code="DEL", city="New Delhi", country="India"),
            Airport(name="Chhatrapati Shivaji Maharaj International Airport", iata_code="BOM", city="Mumbai", country="India"),
            Airport(name="Rajiv Gandhi International Airport", iata_code="HYD", city="Hyderabad", country="India"),
            Airport(name="Chennai International Airport", iata_code="MAA", city="Chennai", country="India"),
        ]
        db.add_all(airports)
        db.flush()

        aircraft_list = [
            Aircraft(airline_id=airlines[0].airline_id, model="Airbus A320neo", registration_no="VT-AVA", total_seats=72),
            Aircraft(airline_id=airlines[1].airline_id, model="Boeing 737 MAX 8", registration_no="VT-SLB", total_seats=72),
            Aircraft(airline_id=airlines[2].airline_id, model="Airbus A321neo", registration_no="VT-HJC", total_seats=72),
        ]
        db.add_all(aircraft_list)
        db.flush()

        for ac in aircraft_list:
            for row in range(1, 13):
                cabin = "BUSINESS" if row <= 2 else "ECONOMY"
                for col in ("A", "B", "C", "D", "E", "F"):
                    db.add(Seat(aircraft_id=ac.aircraft_id, seat_number=f"{row}{col}", cabin_class=cabin))
        db.flush()

        now = datetime.now(timezone.utc).replace(tzinfo=None, second=0, microsecond=0)
        flights = [
            Flight(
                flight_number="AV-101",
                airline_id=airlines[0].airline_id,
                aircraft_id=aircraft_list[0].aircraft_id,
                origin_airport_id=airports[0].airport_id,
                destination_airport_id=airports[1].airport_id,
                departure_time=now + timedelta(days=2, hours=2),
                arrival_time=now + timedelta(days=2, hours=4, minutes=45),
                base_fare=Decimal("5200.00"),
                status="SCHEDULED",
            ),
            Flight(
                flight_number="SL-204",
                airline_id=airlines[1].airline_id,
                aircraft_id=aircraft_list[1].aircraft_id,
                origin_airport_id=airports[0].airport_id,
                destination_airport_id=airports[2].airport_id,
                departure_time=now + timedelta(days=2, hours=5),
                arrival_time=now + timedelta(days=2, hours=6, minutes=45),
                base_fare=Decimal("4100.00"),
                status="SCHEDULED",
            ),
            Flight(
                flight_number="HJ-305",
                airline_id=airlines[2].airline_id,
                aircraft_id=aircraft_list[2].aircraft_id,
                origin_airport_id=airports[1].airport_id,
                destination_airport_id=airports[2].airport_id,
                departure_time=now + timedelta(days=3, hours=3),
                arrival_time=now + timedelta(days=3, hours=5, minutes=10),
                base_fare=Decimal("4800.00"),
                status="SCHEDULED",
            ),
            Flight(
                flight_number="AV-108",
                airline_id=airlines[0].airline_id,
                aircraft_id=aircraft_list[0].aircraft_id,
                origin_airport_id=airports[0].airport_id,
                destination_airport_id=airports[1].airport_id,
                departure_time=now + timedelta(days=4, hours=1),
                arrival_time=now + timedelta(days=4, hours=3, minutes=45),
                base_fare=Decimal("5500.00"),
                status="SCHEDULED",
            ),
        ]
        db.add_all(flights)
        db.flush()

        for flight in flights:
            seats = db.scalars(select(Seat).where(Seat.aircraft_id == flight.aircraft_id)).all()
            for seat in seats:
                fare = (
                    (flight.base_fare * Decimal("1.60")).quantize(Decimal("0.01"))
                    if seat.cabin_class == "BUSINESS"
                    else flight.base_fare
                )
                db.add(
                    FlightSeat(
                        flight_id=flight.flight_id,
                        seat_id=seat.seat_id,
                        status="AVAILABLE",
                        fare=fare,
                    )
                )

    if db.scalar(select(Passenger).where(Passenger.email == "admin@aerovista.example")) is None:
        db.add(
            Passenger(
                name="System Admin",
                email="admin@aerovista.example",
                phone="+91-9000000001",
                password_hash=hash_password("Admin@123"),
                role="ADMIN",
            )
        )

    if db.scalar(select(Passenger).where(Passenger.email == "passenger@aerovista.example")) is None:
        db.add(
            Passenger(
                name="Aarav Sharma",
                email="passenger@aerovista.example",
                phone="+91-9000000002",
                password_hash=hash_password("Passenger@123"),
                role="PASSENGER",
            )
        )

    db.commit()


if __name__ == "__main__":
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        seed_database(session)
    print("Seed data applied successfully.")
