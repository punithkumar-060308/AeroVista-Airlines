import { Link } from "react-router-dom";
import { formatCurrency, formatDateTime, formatDuration } from "../utils/format";

export function FlightCard({ flight }) {
  return (
    <div className="card card-interactive flight-ticket">
      <div className="flight-ticket-main">
        <div style={{ display: "flex", alignItems: "center", gap: "0.55rem", marginBottom: "0.45rem" }}>
          <span className="badge" style={{ background: "var(--indigo-soft)", color: "var(--primary)" }}>
            {flight.airline.name}
          </span>
          <span className="muted mono" style={{ fontWeight: 700, fontSize: "0.85rem" }}>
            {flight.flight_number}
          </span>
        </div>

        <div className="route-line">
          <div>
            <strong className="mono" style={{ fontSize: "1.25rem" }}>
              {flight.origin_airport.iata_code}
            </strong>
            <div className="muted" style={{ fontSize: "0.8rem" }}>
              {flight.origin_airport.city}
            </div>
          </div>

          <div className="route-track" aria-hidden="true">
            <span className="route-track-plane">&#9992;</span>
          </div>

          <div>
            <strong className="mono" style={{ fontSize: "1.25rem" }}>
              {flight.destination_airport.iata_code}
            </strong>
            <div className="muted" style={{ fontSize: "0.8rem" }}>
              {flight.destination_airport.city}
            </div>
          </div>

          <span className="muted" style={{ marginLeft: "0.4rem", fontSize: "0.85rem" }}>
            &bull; {formatDuration(flight.duration_minutes)}
          </span>
        </div>

        <p className="muted" style={{ margin: "0.5rem 0 0", fontSize: "0.85rem" }}>
          Departs: {formatDateTime(flight.departure_time)} &bull; Arrives:{" "}
          {formatDateTime(flight.arrival_time)}
        </p>
      </div>

      <div className="flight-ticket-divider" aria-hidden="true" />

      <div className="flight-ticket-stub">
        <div style={{ fontSize: "1.45rem", fontWeight: 800, color: "var(--primary)" }}>
          {formatCurrency(flight.base_fare)}
        </div>
        <div className="muted" style={{ marginBottom: "0.75rem", fontSize: "0.84rem" }}>
          {flight.available_seats} seats available
        </div>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          <Link to={`/flights/${flight.flight_id}`} className="btn btn-secondary">
            Details
          </Link>
          <Link to={`/flights/${flight.flight_id}/seats`} className="btn btn-primary">
            Select Seats
          </Link>
        </div>
      </div>
    </div>
  );
}
