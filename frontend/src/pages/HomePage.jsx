import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { listAirports } from "../api/flightApi";
import { SearchForm } from "../components/SearchForm";

export function HomePage() {
  const [airports, setAirports] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    listAirports().then(setAirports).catch(() => setAirports([]));
  }, []);

  const handleSearch = (params) => {
    const query = new URLSearchParams();
    if (params.origin) query.set("origin", params.origin);
    if (params.destination) query.set("destination", params.destination);
    if (params.travel_date) query.set("travel_date", params.travel_date);
    query.set("passengers", String(params.passengers || 1));
    navigate(`/flights?${query.toString()}`);
  };

  return (
    <div className="container">
      <div className="hero">
        <h1>
          <span className="hero-plane" aria-hidden="true">
            &#9992;
          </span>
          Book Your Next Flight with AeroVista
        </h1>
        <p>
          Real-time MySQL-backed seat inventory, transparent fares, and instant digital boarding
          references.
        </p>
        <div className="feature-strip">
          <div className="feature-pill">
            <strong>Live Seat Locking</strong>
            <span>Transactional inventory prevents double-booking</span>
          </div>
          <div className="feature-pill">
            <strong>Instant E-Tickets</strong>
            <span>Receive booking reference &amp; seat numbers immediately</span>
          </div>
          <div className="feature-pill">
            <strong>Flexible Cancellation</strong>
            <span>80% refund up to 24 hours before departure</span>
          </div>
        </div>
      </div>
      <SearchForm airports={airports} onSearch={handleSearch} />

      <div className="card">
        <h3 style={{ marginTop: 0, marginBottom: "0.75rem" }}>Popular Routes</h3>
        <div className="route-chips">
          {[
            { origin: "BLR", destination: "DEL", label: "Bengaluru → New Delhi" },
            { origin: "DEL", destination: "BOM", label: "New Delhi → Mumbai" },
            { origin: "BLR", destination: "BOM", label: "Bengaluru → Mumbai" },
            { origin: "BLR", destination: "MAA", label: "Bengaluru → Chennai" },
            { origin: "HYD", destination: "DEL", label: "Hyderabad → New Delhi" },
          ].map((route) => (
            <button
              key={route.label}
              type="button"
              className="route-chip"
              onClick={() => handleSearch({ ...route, passengers: 1 })}
            >
              <span>&#9992;</span> {route.label}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
