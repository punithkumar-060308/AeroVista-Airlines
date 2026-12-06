from datetime import date, datetime, timezone
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import bad_request, not_found
from app.models.flight import Flight
from app.repositories.airport_repo import AirportRepository
from app.repositories.flight_repo import FlightRepository
from app.schemas.airport import AirlineResponse, AirportResponse
from app.schemas.flight import FlightResponse, FlightSeatResponse


class FlightService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.flight_repo = FlightRepository(db)
        self.airport_repo = AirportRepository(db)

    def list_airports(self, query: str | None = None) -> list[AirportResponse]:
        airports = self.airport_repo.list_airports(query=query)
        return [AirportResponse.model_validate(a) for a in airports]

    def search_flights(
        self,
        origin: str | None = None,
        destination: str | None = None,
        travel_date: date | None = None,
        passengers: int = 1,
        cabin_class: str | None = None,
        sort_by: str = "departure",
    ) -> list[FlightResponse]:
        if passengers < 1 or passengers > settings.MAX_PASSENGERS_PER_BOOKING:
            raise bad_request(
                "INVALID_PASSENGER_COUNT",
                f"Passenger count must be between 1 and {settings.MAX_PASSENGERS_PER_BOOKING}.",
            )
        if origin and destination and origin.upper() == destination.upper():
            raise bad_request(
                "SAME_ORIGIN_DESTINATION",
                "Origin and destination airports must be different.",
            )

        now_utc = datetime.now(timezone.utc).replace(tzinfo=None)
        flights = self.flight_repo.search_flights(
            origin_iata=origin,
            destination_iata=destination,
            travel_date=travel_date,
            now_utc=now_utc,
        )

        results: list[FlightResponse] = []
        for flight in flights:
            available = self.flight_repo.count_available_seats(
                flight.flight_id, cabin_class=cabin_class
            )
            if available >= passengers:
                results.append(self._to_flight_response(flight, available))

        if sort_by == "fare":
            results.sort(key=lambda f: f.base_fare)
        elif sort_by == "duration":
            results.sort(key=lambda f: f.duration_minutes)

        return results

    def get_flight(self, flight_id: int) -> FlightResponse:
        flight = self.flight_repo.get_flight(flight_id)
        if flight is None:
            raise not_found("FLIGHT_NOT_FOUND", f"Flight {flight_id} was not found.")
        available = self.flight_repo.count_available_seats(flight.flight_id)
        return self._to_flight_response(flight, available)

    def get_flight_seats(self, flight_id: int) -> list[FlightSeatResponse]:
        flight = self.flight_repo.get_flight(flight_id)
        if flight is None:
            raise not_found("FLIGHT_NOT_FOUND", f"Flight {flight_id} was not found.")
        flight_seats = self.flight_repo.get_flight_seats(flight_id)
        return [
            FlightSeatResponse(
                flight_seat_id=fs.flight_seat_id,
                flight_id=fs.flight_id,
                seat_id=fs.seat_id,
                seat_number=fs.seat.seat_number,
                cabin_class=fs.seat.cabin_class,
                status=fs.status,
                fare=fs.fare,
            )
            for fs in flight_seats
        ]

    @staticmethod
    def _to_flight_response(flight: Flight, available_seats: int) -> FlightResponse:
        duration_minutes = int((flight.arrival_time - flight.departure_time).total_seconds() // 60)
        return FlightResponse(
            flight_id=flight.flight_id,
            flight_number=flight.flight_number,
            airline=AirlineResponse.model_validate(flight.airline),
            origin_airport=AirportResponse.model_validate(flight.origin_airport),
            destination_airport=AirportResponse.model_validate(flight.destination_airport),
            departure_time=flight.departure_time,
            arrival_time=flight.arrival_time,
            base_fare=flight.base_fare,
            status=flight.status,
            available_seats=available_seats,
            duration_minutes=duration_minutes,
        )
