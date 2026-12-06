from datetime import datetime, timedelta, timezone
from decimal import Decimal
import httpx
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import bad_request
from app.schemas.airport import AirlineCreate, AirportCreate
from app.schemas.flight import FlightCreate, FlightResponse
from app.services.admin_service import AdminService


class LiveFlightService:
    OPENSKY_INDIA_URL = (
        "https://opensky-network.org/api/states/all"
        "?lamin=6.0&lomin=68.0&lamax=36.0&lomax=97.0"
    )
    AVIATIONSTACK_URL = "http://api.aviationstack.com/v1/flights"

    def __init__(self, db: Session) -> None:
        self.db = db

    def get_live_radar(
        self,
        limit: int = 10,
        origin: str | None = None,
        destination: str | None = None,
    ) -> dict:
        """Fetch live flights from Aviationstack (if configured) or OpenSky Network."""
        if settings.AVIATIONSTACK_API_KEY:
            return self._get_aviationstack_live(
                limit=limit, origin=origin, destination=destination
            )
        return self._get_opensky_live(limit=limit)

    def _get_aviationstack_live(
        self,
        limit: int = 10,
        origin: str | None = None,
        destination: str | None = None,
    ) -> dict:
        params: dict[str, str | int] = {
            "access_key": settings.AVIATIONSTACK_API_KEY,
            "limit": limit,
        }
        if origin:
            params["dep_iata"] = origin.upper()
        if destination:
            params["arr_iata"] = destination.upper()

        try:
            resp = httpx.get(
                self.AVIATIONSTACK_URL,
                params=params,
                timeout=15.0,
            )
            resp.raise_for_status()
            payload = resp.json()
        except Exception as exc:
            raise bad_request("LIVE_API_UNAVAILABLE", f"Aviationstack feed unavailable: {exc}")

        if "error" in payload:
            msg = payload["error"].get("message", "Aviationstack API error")
            raise bad_request("LIVE_API_ERROR", msg)

        rows = payload.get("data") or []
        flights = []
        for item in rows[:limit]:
            fl = item.get("flight") or {}
            dep = item.get("departure") or {}
            arr = item.get("arrival") or {}
            airline = item.get("airline") or {}
            callsign = fl.get("iata") or fl.get("icao") or fl.get("number")
            if not callsign:
                continue
            status_raw = str(item.get("flight_status") or "scheduled").upper()
            flights.append(
                {
                    "icao24": fl.get("icao") or callsign,
                    "callsign": callsign,
                    "airline_name": airline.get("name") or "Unknown Airline",
                    "airline_iata": airline.get("iata") or "XX",
                    "origin_iata": dep.get("iata") or "---",
                    "destination_iata": arr.get("iata") or "---",
                    "scheduled_departure": dep.get("scheduled"),
                    "scheduled_arrival": arr.get("scheduled"),
                    "origin_country": f"{dep.get('iata', '---')} -> {arr.get('iata', '---')}",
                    "altitude_m": dep.get("delay") or 0,
                    "speed_kmh": arr.get("delay") or 0,
                    "status": status_raw,
                }
            )

        return {
            "source": "Aviationstack Live API",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "total_in_region": payload.get("pagination", {}).get("total", len(flights)),
            "flights": flights,
        }

    def _get_opensky_live(self, limit: int = 10) -> dict:
        try:
            resp = httpx.get(self.OPENSKY_INDIA_URL, timeout=12.0)
            resp.raise_for_status()
            data = resp.json()
        except Exception as exc:
            raise bad_request("LIVE_API_UNAVAILABLE", f"Live radar feed unavailable: {exc}")

        states = data.get("states") or []
        flights = []
        for s in states:
            callsign = (s[1] or "").strip()
            if not callsign:
                continue
            altitude_m = s[7] or s[13] or 0
            velocity_ms = s[9] or 0
            on_ground = bool(s[8])
            flights.append(
                {
                    "icao24": s[0],
                    "callsign": callsign,
                    "origin_country": s[2],
                    "latitude": s[6],
                    "longitude": s[5],
                    "altitude_m": round(float(altitude_m), 1) if altitude_m else 0,
                    "speed_kmh": round(float(velocity_ms) * 3.6, 1) if velocity_ms else 0,
                    "status": "ON_GROUND" if on_ground else "IN_FLIGHT",
                }
            )
            if len(flights) >= limit:
                break

        return {
            "source": "OpenSky Network Live API",
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "total_in_region": len(states),
            "flights": flights,
        }

    def sync_live_flights(self, limit: int = 6) -> list[FlightResponse]:
        """Import live flights from Aviationstack (if key set) or OpenSky into MySQL."""
        admin_service = AdminService(self.db)
        radar = self.get_live_radar(limit=limit)
        airports = admin_service.airport_repo.list_airports()
        airlines = admin_service.airport_repo.list_airlines()
        aircraft_list = admin_service.airport_repo.list_aircraft()
        if len(airports) < 2 or not airlines or not aircraft_list:
            raise bad_request("MISSING_REFERENCE_DATA", "Reference airports/airlines/aircraft required.")

        airport_by_iata = {a.iata_code: a for a in airports}
        airline_by_code = {a.code: a for a in airlines}
        now_utc = datetime.now(timezone.utc).replace(tzinfo=None, second=0, microsecond=0)
        created: list[FlightResponse] = []

        for idx, live in enumerate(radar["flights"][:limit]):
            orig_code = str(live.get("origin_iata") or "").upper()
            dest_code = str(live.get("destination_iata") or "").upper()

            if len(orig_code) == 3 and orig_code.isalpha() and orig_code not in airport_by_iata:
                created_ap = admin_service.create_airport(
                    AirportCreate(
                        name=f"{orig_code} International Airport",
                        iata_code=orig_code,
                        city=orig_code,
                        country="International",
                    )
                )
                airport_by_iata[orig_code] = admin_service.airport_repo.get_airport(created_ap.airport_id)

            if len(dest_code) == 3 and dest_code.isalpha() and dest_code not in airport_by_iata:
                created_ap = admin_service.create_airport(
                    AirportCreate(
                        name=f"{dest_code} International Airport",
                        iata_code=dest_code,
                        city=dest_code,
                        country="International",
                    )
                )
                airport_by_iata[dest_code] = admin_service.airport_repo.get_airport(created_ap.airport_id)

            orig = airport_by_iata.get(orig_code) or airports[idx % len(airports)]
            dest = airport_by_iata.get(dest_code) or airports[(idx + 1) % len(airports)]
            if orig.airport_id == dest.airport_id:
                dest = airports[(idx + 1) % len(airports)]

            al_code = str(live.get("airline_iata") or "").upper()[:10]
            if al_code and al_code != "XX" and al_code not in airline_by_code:
                created_al = admin_service.create_airline(
                    AirlineCreate(
                        name=str(live.get("airline_name") or al_code)[:120],
                        code=al_code,
                    )
                )
                airline_by_code[al_code] = admin_service.airport_repo.get_airline(created_al.airline_id)

            airline = airline_by_code.get(al_code) or airlines[idx % len(airlines)]
            ac = next((a for a in aircraft_list if a.airline_id == airline.airline_id), aircraft_list[0])

            dep_time = now_utc + timedelta(hours=3 + idx * 3)
            arr_time = dep_time + timedelta(minutes=115 + (idx % 3) * 25)
            fare = Decimal(str(4400 + (idx % 4) * 750)).quantize(Decimal("0.01"))

            payload = FlightCreate(
                flight_number=str(live["callsign"])[:20],
                airline_id=airline.airline_id,
                aircraft_id=ac.aircraft_id,
                origin_airport_id=orig.airport_id,
                destination_airport_id=dest.airport_id,
                departure_time=dep_time,
                arrival_time=arr_time,
                base_fare=fare,
            )
            created.append(admin_service.create_flight(payload))

        return created
