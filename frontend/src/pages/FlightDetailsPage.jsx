import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { getErrorMessage } from "../api/client";
import { getFlight } from "../api/flightApi";
import { LoadingState } from "../components/LoadingState";
import { formatCurrency, formatDateTime, formatDuration } from "../utils/format";

export function FlightDetailsPage() {
  const { flightId } = useParams();
  const [flight, setFlight] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    setLoading(true);
    getFlight(flightId)
      .then(setFlight)
      .catch((err) => setError(getErrorMessage(err, "Flight not found.")))
      .finally(() => setLoading(false));
  }, [flightId]);

  if (loading) {
    return (
      <div className="container">
        <LoadingState message="Loading flight details..." />
      </div>
    );
  }

  if (error || !flight) {
    return (
      <div className="container">
        <div className="alert alert-error">{error || "Flight not found."}</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="card">
        <div className="row-between">
          <div>
            <h2 style={{ marginTop: 0 }}>
              {flight.flight_number} &mdash; {flight.airline.name}
            </h2>
            <p className="muted">
              Status: <span className="badge badge-success">{flight.status}</span>
            </p>
          </div>
          <div style={{ textAlign: "right" }}>
            <div style={{ fontSize: "1.4rem", fontWeight: 700, color: "var(--primary)" }}>
              {formatCurrency(flight.base_fare)}
            </div>
            <div className="muted">{flight.available_seats} seats available</div>
          </div>
        </div>

        <div className="grid grid-2" style={{ marginTop: "1rem" }}>
          <div>
            <strong>Origin</strong>
            <p className="muted">
              {flight.origin_airport.name} ({flight.origin_airport.iata_code})
              <br />
              {flight.origin_airport.city}, {flight.origin_airport.country}
              <br />
              Departs: {formatDateTime(flight.departure_time)}
            </p>
          </div>
          <div>
            <strong>Destination</strong>
            <p className="muted">
              {flight.destination_airport.name} ({flight.destination_airport.iata_code})
              <br />
              {flight.destination_airport.city}, {flight.destination_airport.country}
              <br />
              Arrives: {formatDateTime(flight.arrival_time)} (
              {formatDuration(flight.duration_minutes)})
            </p>
          </div>
        </div>

        <div style={{ display: "flex", gap: "0.75rem", marginTop: "1rem", flexWrap: "wrap" }}>
          <Link to={`/flights/${flight.flight_id}/seats`} className="btn btn-primary">
            Select Seats &amp; Book
          </Link>
          <Link to="/flights" className="btn btn-secondary">
            Back to Search
          </Link>
          <Link to="/" className="btn btn-secondary">
            &larr; Back to Menu
          </Link>
        </div>
      </div>
    </div>
  );
}
