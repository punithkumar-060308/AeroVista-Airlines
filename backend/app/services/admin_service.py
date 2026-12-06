from datetime import datetime, timedelta, timezone
from decimal import Decimal
import json
import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import bad_request, conflict, not_found
from app.models.aircraft import Aircraft
from app.models.airline import Airline
from app.models.airport import Airport
from app.models.flight import Flight
from app.models.flight_seat import FlightSeat
from app.models.seat import Seat
from app.repositories.airport_repo import AirportRepository
from app.repositories.booking_repo import BookingRepository
from app.repositories.flight_repo import FlightRepository
from app.schemas.airport import (
    AircraftCreate,
    AircraftResponse,
    AirlineCreate,
    AirlineResponse,
    AirportCreate,
    AirportResponse,
)
from app.schemas.booking import BookingResponse
from app.schemas.flight import FlightCreate, FlightResponse, FlightStatusUpdate, FlightUpdate
from app.services.booking_service import BookingService
from app.services.flight_service import FlightService


class AdminService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.airport_repo = AirportRepository(db)
        self.flight_repo = FlightRepository(db)
        self.booking_repo = BookingRepository(db)

    def list_airlines(self) -> list[AirlineResponse]:
        return [AirlineResponse.model_validate(a) for a in self.airport_repo.list_airlines()]

    def create_airline(self, payload: AirlineCreate) -> AirlineResponse:
        code = payload.code.upper().strip()
        if self.airport_repo.get_airline_by_code(code) is not None:
            raise conflict("AIRLINE_EXISTS", f"Airline code {code} already exists.")
        airline = Airline(name=payload.name.strip(), code=code)
        self.airport_repo.create_airline(airline)
        self.db.commit()
        self.db.refresh(airline)
        return AirlineResponse.model_validate(airline)

    def create_airport(self, payload: AirportCreate) -> AirportResponse:
        iata = payload.iata_code.upper().strip()
        if self.airport_repo.get_airport_by_iata(iata) is not None:
            raise conflict("AIRPORT_EXISTS", f"Airport {iata} already exists.")
        airport = Airport(
            name=payload.name.strip(),
            iata_code=iata,
            city=payload.city.strip(),
            country=payload.country.strip(),
        )
        self.airport_repo.create_airport(airport)
        self.db.commit()
        self.db.refresh(airport)
        return AirportResponse.model_validate(airport)

    def list_aircraft(self) -> list[AircraftResponse]:
        return [AircraftResponse.model_validate(ac) for ac in self.airport_repo.list_aircraft()]

    def create_aircraft(self, payload: AircraftCreate) -> AircraftResponse:
        if self.airport_repo.get_airline(payload.airline_id) is None:
            raise not_found("AIRLINE_NOT_FOUND", "Airline not found.")
        total_seats = payload.rows * payload.seats_per_row
        aircraft = Aircraft(
            airline_id=payload.airline_id,
            model=payload.model.strip(),
            registration_no=payload.registration_no.upper().strip(),
            total_seats=total_seats,
        )
        letters = ["A", "B", "C", "D", "E", "F"][: payload.seats_per_row]
        seats: list[Seat] = []
        for row in range(1, payload.rows + 1):
            cabin = "BUSINESS" if row <= payload.business_rows else "ECONOMY"
            for letter in letters:
                seats.append(Seat(seat_number=f"{row}{letter}", cabin_class=cabin))

        self.airport_repo.create_aircraft_with_seats(aircraft, seats)
        self.db.commit()
        self.db.refresh(aircraft)
        return AircraftResponse.model_validate(aircraft)

    def list_all_flights(self) -> list[FlightResponse]:
        flights = self.flight_repo.list_all_flights()
        return [
            FlightService._to_flight_response(
                f, self.flight_repo.count_available_seats(f.flight_id)
            )
            for f in flights
        ]

    def create_flight(self, payload: FlightCreate) -> FlightResponse:
        if self.airport_repo.get_airline(payload.airline_id) is None:
            raise not_found("AIRLINE_NOT_FOUND", "Airline not found.")
        if self.airport_repo.get_aircraft(payload.aircraft_id) is None:
            raise not_found("AIRCRAFT_NOT_FOUND", "Aircraft not found.")
        if self.airport_repo.get_airport(payload.origin_airport_id) is None:
            raise not_found("ORIGIN_AIRPORT_NOT_FOUND", "Origin airport not found.")
        if self.airport_repo.get_airport(payload.destination_airport_id) is None:
            raise not_found("DESTINATION_AIRPORT_NOT_FOUND", "Destination airport not found.")

        seats = self.flight_repo.get_seats_by_aircraft(payload.aircraft_id)
        if not seats:
            raise bad_request("NO_AIRCRAFT_SEATS", "Selected aircraft has no physical seats configured.")

        flight = Flight(
            flight_number=payload.flight_number.upper().strip(),
            airline_id=payload.airline_id,
            aircraft_id=payload.aircraft_id,
            origin_airport_id=payload.origin_airport_id,
            destination_airport_id=payload.destination_airport_id,
            departure_time=payload.departure_time,
            arrival_time=payload.arrival_time,
            base_fare=payload.base_fare,
            status="SCHEDULED",
        )
        flight_seats = [
            FlightSeat(
                seat_id=s.seat_id,
                status="AVAILABLE",
                fare=(
                    (payload.base_fare * Decimal("1.60")).quantize(Decimal("0.01"))
                    if s.cabin_class == "BUSINESS"
                    else payload.base_fare
                ),
            )
            for s in seats
        ]
        self.flight_repo.create_flight_with_inventory(flight, flight_seats)
        self.db.commit()

        created = self.flight_repo.get_flight(flight.flight_id)
        assert created is not None
        return FlightService._to_flight_response(
            created, self.flight_repo.count_available_seats(created.flight_id)
        )

    def update_flight(self, flight_id: int, payload: FlightUpdate) -> FlightResponse:
        flight = self.flight_repo.get_flight(flight_id)
        if flight is None:
            raise not_found("FLIGHT_NOT_FOUND", f"Flight {flight_id} not found.")

        dep = payload.departure_time or flight.departure_time
        arr = payload.arrival_time or flight.arrival_time
        if arr <= dep:
            raise bad_request("INVALID_FLIGHT_TIMES", "Arrival time must be after departure time.")

        flight.departure_time = dep
        flight.arrival_time = arr
        if payload.base_fare is not None:
            flight.base_fare = payload.base_fare
        self.db.commit()
        return FlightService._to_flight_response(
            flight, self.flight_repo.count_available_seats(flight.flight_id)
        )

    def update_flight_status(self, flight_id: int, payload: FlightStatusUpdate) -> FlightResponse:
        flight = self.flight_repo.get_flight(flight_id)
        if flight is None:
            raise not_found("FLIGHT_NOT_FOUND", f"Flight {flight_id} not found.")
        flight.status = payload.status
        self.db.commit()
        return FlightService._to_flight_response(
            flight, self.flight_repo.count_available_seats(flight.flight_id)
        )

    def list_all_bookings(self) -> list[BookingResponse]:
        bookings = self.booking_repo.list_all()
        return [BookingService._to_booking_response(b) for b in bookings]

    def generate_flights_with_gemini(self, count: int = 8) -> list[FlightResponse]:
        if not settings.GEMINI_API_KEY:
            raise bad_request(
                "GEMINI_API_KEY_MISSING",
                "GEMINI_API_KEY is not configured in backend/.env.",
            )

        airports = self.airport_repo.list_airports()
        airlines = self.airport_repo.list_airlines()
        aircraft_list = self.airport_repo.list_aircraft()
        if len(airports) < 2 or not airlines or not aircraft_list:
            raise bad_request(
                "MISSING_REFERENCE_DATA",
                "Need at least 2 airports, 1 airline, and 1 aircraft before generating flights.",
            )

        iata_codes = [a.iata_code for a in airports]
        airline_codes = [a.code for a in airlines]
        now_utc = datetime.now(timezone.utc).replace(tzinfo=None, second=0, microsecond=0)

        prompt = (
            f"Generate {count} realistic domestic/regional flight schedules starting after "
            f"{now_utc.isoformat()} (within the next 1 to 7 days). "
            f"Use ONLY origin_iata and destination_iata from {iata_codes} (origin != destination). "
            f"Use ONLY airline_code from {airline_codes}. "
            "Return a JSON array of objects with exact keys: "
            "flight_number (string like 'AV-412'), airline_code (string), "
            "origin_iata (3-letter string), destination_iata (3-letter string), "
            "departure_time (ISO-8601 string YYYY-MM-DDTHH:MM:SS), "
            "duration_minutes (integer between 60 and 240), "
            "base_fare (number between 3200 and 9500)."
        )

        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{settings.GEMINI_MODEL}:generateContent"
        )
        headers = {"x-goog-api-key": settings.GEMINI_API_KEY}
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseMimeType": "application/json",
                "temperature": 0.4,
            },
        }

        try:
            resp = httpx.post(url, headers=headers, json=body, timeout=30.0)
            resp.raise_for_status()
            data = resp.json()
            raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
            items = json.loads(raw_text)
        except Exception as exc:
            raise bad_request("GEMINI_API_ERROR", f"Failed to fetch flights from Gemini API: {exc}")

        airport_by_iata = {a.iata_code: a for a in airports}
        airline_by_code = {a.code: a for a in airlines}
        created_flights: list[FlightResponse] = []

        for idx, item in enumerate(items[:count]):
            orig = airport_by_iata.get(str(item.get("origin_iata", "")).upper())
            dest = airport_by_iata.get(str(item.get("destination_iata", "")).upper())
            airline = airline_by_code.get(str(item.get("airline_code", "")).upper()) or airlines[0]
            if orig is None or dest is None or orig.airport_id == dest.airport_id:
                continue

            ac = next((a for a in aircraft_list if a.airline_id == airline.airline_id), aircraft_list[0])
            try:
                dep_time = datetime.fromisoformat(str(item["departure_time"]).replace("Z", ""))
                duration = max(45, min(600, int(item.get("duration_minutes", 120))))
                arr_time = dep_time + timedelta(minutes=duration)
                fare = Decimal(str(item.get("base_fare", 4500))).quantize(Decimal("0.01"))
                if fare <= 0:
                    continue
            except (KeyError, ValueError, TypeError):
                continue

            payload = FlightCreate(
                flight_number=str(item.get("flight_number", f"{airline.code}-{400 + idx}"))[:20],
                airline_id=airline.airline_id,
                aircraft_id=ac.aircraft_id,
                origin_airport_id=orig.airport_id,
                destination_airport_id=dest.airport_id,
                departure_time=dep_time,
                arrival_time=arr_time,
                base_fare=fare,
            )
            created_flights.append(self.create_flight(payload))

        return created_flights
