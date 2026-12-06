import { useCallback, useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { getErrorMessage } from "../api/client";
import { getLiveRadar, listAirports, searchFlights } from "../api/flightApi";
import { FlightCard } from "../components/FlightCard";
import { LoadingState } from "../components/LoadingState";
import { SearchForm } from "../components/SearchForm";

export function FlightSearchPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [airports, setAirports] = useState([]);
  const [flights, setFlights] = useState([]);
  const [radar, setRadar] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);

  const origin = searchParams.get("origin") || "";
  const destination = searchParams.get("destination") || "";
  const travelDate = searchParams.get("travel_date") || "";
  const passengers = Number(searchParams.get("passengers") || 1);

  useEffect(() => {
    listAirports().then(setAirports).catch(() => setAirports([]));
  }, []);

  const fetchAll = useCallback(
    async (showLoader = false) => {
      if (showLoader) setLoading(true);
      setError("");
      try {
        const [flightData, radarData] = await Promise.all([
          searchFlights({
            origin: origin || undefined,
            destination: destination || undefined,
            travel_date: travelDate || undefined,
            passengers,
          }),
          getLiveRadar({
            limit: 6,
            origin: origin || undefined,
            destination: destination || undefined,
          }).catch(() => null),
        ]);
        setFlights(flightData);
        if (radarData) setRadar(radarData);
        setLastUpdated(new Date().toLocaleTimeString());
      } catch (err) {
        setError(getErrorMessage(err, "Unable to search flights."));
      } finally {
        setLoading(false);
      }
    },
    [origin, destination, travelDate, passengers]
  );

  useEffect(() => {
    fetchAll(true);
    const interval = setInterval(() => fetchAll(false), 30000);
    return () => clearInterval(interval);
  }, [fetchAll]);

  const handleSearch = (params) => {
    const next = new URLSearchParams();
    if (params.origin) next.set("origin", params.origin);
    if (params.destination) next.set("destination", params.destination);
    if (params.travel_date) next.set("travel_date", params.travel_date);
    next.set("passengers", String(params.passengers || 1));
    setSearchParams(next);
  };

  return (
    <div className="container">
      <div className="row-between" style={{ marginBottom: "0.75rem" }}>
        <h2 style={{ margin: 0 }}>Search Flights</h2>
        <div style={{ display: "flex", alignItems: "center", gap: "0.65rem", flexWrap: "wrap" }}>
          <span className="badge badge-success">
            &#9679; Live Updates {lastUpdated ? `(${lastUpdated})` : ""}
          </span>
          <button type="button" className="btn btn-secondary" onClick={() => fetchAll(true)}>
            Refresh
          </button>
          <Link to="/" className="btn btn-secondary">
            &larr; Back to Menu
          </Link>
        </div>
      </div>

      <SearchForm
        airports={airports}
        initialValues={{ origin, destination, travel_date: travelDate, passengers }}
        onSearch={handleSearch}
      />

      {loading && <LoadingState message="Searching available flights..." />}
      {error && <div className="alert alert-error">{error}</div>}
      {!loading && !error && flights.length === 0 && (
        <div className="card">
          <div className="row-between">
            <p className="muted" style={{ margin: 0 }}>
              No bookable flights matched your search criteria
              {travelDate ? ` on ${travelDate}` : ""}.
            </p>
            {travelDate && (
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => handleSearch({ origin, destination, travel_date: "", passengers })}
              >
                Show All Dates
              </button>
            )}
          </div>
        </div>
      )}
      {!loading &&
        !error &&
        flights.map((flight, index) => (
          <div
            key={flight.flight_id}
            style={{ animation: "fadeSlideUp 0.35s ease-out both", animationDelay: `${index * 60}ms` }}
          >
            <FlightCard flight={flight} />
          </div>
        ))}

      {radar && radar.flights?.length > 0 && (
        <div className="card" style={{ marginTop: "1.5rem" }}>
          <div className="row-between" style={{ marginBottom: "0.75rem" }}>
            <h3 style={{ margin: 0 }}>Live Flight Feed ({radar.source})</h3>
            <span className="muted">{radar.total_in_region} live flights tracked</span>
          </div>
          <div className="table-responsive">
            <table>
              <thead>
                {radar.source.includes("Aviationstack") ? (
                  <tr>
                    <th>Flight</th>
                    <th>Airline</th>
                    <th>Route</th>
                    <th>Dep Delay</th>
                    <th>Status</th>
                  </tr>
                ) : (
                  <tr>
                    <th>Callsign</th>
                    <th>Country</th>
                    <th>Altitude</th>
                    <th>Speed</th>
                    <th>Status</th>
                  </tr>
                )}
              </thead>
              <tbody>
                {radar.flights.map((rf) =>
                  radar.source.includes("Aviationstack") ? (
                    <tr key={`${rf.icao24}-${rf.callsign}`}>
                      <td>
                        <strong>{rf.callsign}</strong>
                      </td>
                      <td>{rf.airline_name}</td>
                      <td>{rf.origin_country}</td>
                      <td>{rf.altitude_m ? `${rf.altitude_m} min` : "On Time"}</td>
                      <td>
                        <span className="badge badge-success">{rf.status}</span>
                      </td>
                    </tr>
                  ) : (
                    <tr key={`${rf.icao24}-${rf.callsign}`}>
                      <td>
                        <strong>{rf.callsign}</strong>
                      </td>
                      <td>{rf.origin_country}</td>
                      <td>{rf.altitude_m} m</td>
                      <td>{rf.speed_kmh} km/h</td>
                      <td>
                        <span className="badge badge-success">{rf.status}</span>
                      </td>
                    </tr>
                  )
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
