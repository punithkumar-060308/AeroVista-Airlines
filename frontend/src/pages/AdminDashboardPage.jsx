import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  createAdminFlight,
  generateAiFlights,
  listAdminAircraft,
  listAdminAirlines,
  listAdminBookings,
  listAdminFlights,
  syncLiveFlights,
  updateAdminFlightStatus,
} from "../api/adminApi";
import { getErrorMessage } from "../api/client";
import { listAirports } from "../api/flightApi";
import { LoadingState } from "../components/LoadingState";
import { formatCurrency, formatDateTime } from "../utils/format";

export function AdminDashboardPage() {
  const [flights, setFlights] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [airlines, setAirlines] = useState([]);
  const [aircraft, setAircraft] = useState([]);
  const [airports, setAirports] = useState([]);
  const [loading, setLoading] = useState(true);
  const [generating, setGenerating] = useState(false);
  const [syncingLive, setSyncingLive] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const [form, setForm] = useState({
    flight_number: "",
    airline_id: "",
    aircraft_id: "",
    origin_airport_id: "",
    destination_airport_id: "",
    departure_time: "",
    arrival_time: "",
    base_fare: "5000",
  });

  const loadAdminData = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [fl, bk, al, ac, ap] = await Promise.all([
        listAdminFlights(),
        listAdminBookings(),
        listAdminAirlines(),
        listAdminAircraft(),
        listAirports(),
      ]);
      setFlights(fl);
      setBookings(bk);
      setAirlines(al);
      setAircraft(ac);
      setAirports(ap);
    } catch (err) {
      setError(getErrorMessage(err, "Failed to load admin data."));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAdminData();
  }, [loadAdminData]);

  const handleStatusChange = async (flightId, status) => {
    setError("");
    setSuccess("");
    try {
      await updateAdminFlightStatus(flightId, status);
      setSuccess(`Updated flight #${flightId} status to ${status}.`);
      await loadAdminData();
    } catch (err) {
      setError(getErrorMessage(err, "Failed to update flight status."));
    }
  };

  const handleCreateFlight = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");
    try {
      await createAdminFlight({
        flight_number: form.flight_number,
        airline_id: Number(form.airline_id),
        aircraft_id: Number(form.aircraft_id),
        origin_airport_id: Number(form.origin_airport_id),
        destination_airport_id: Number(form.destination_airport_id),
        departure_time: form.departure_time,
        arrival_time: form.arrival_time,
        base_fare: Number(form.base_fare),
      });
      setSuccess(`Created flight ${form.flight_number}.`);
      await loadAdminData();
    } catch (err) {
      setError(getErrorMessage(err, "Failed to create flight."));
    }
  };

  const handleGenerateAiFlights = async () => {
    setGenerating(true);
    setError("");
    setSuccess("");
    try {
      const created = await generateAiFlights(8);
      setSuccess(`Generated ${created.length} new flights via Gemini AI.`);
      await loadAdminData();
    } catch (err) {
      setError(getErrorMessage(err, "Failed to generate flights with Gemini AI."));
    } finally {
      setGenerating(false);
    }
  };

  const handleSyncLiveFlights = async () => {
    setSyncingLive(true);
    setError("");
    setSuccess("");
    try {
      const synced = await syncLiveFlights(6);
      setSuccess(`Synced ${synced.length} live flights from OpenSky API.`);
      await loadAdminData();
    } catch (err) {
      setError(getErrorMessage(err, "Failed to sync live flights."));
    } finally {
      setSyncingLive(false);
    }
  };

  if (loading) {
    return (
      <div className="container">
        <LoadingState message="Loading administrator dashboard..." />
      </div>
    );
  }

  return (
    <div className="container">
      <div className="row-between" style={{ marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>Admin Operations Dashboard</h2>
        <div style={{ display: "flex", gap: "0.6rem", flexWrap: "wrap" }}>
          <Link to="/" className="btn btn-secondary">
            &larr; Back to Menu
          </Link>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleSyncLiveFlights}
            disabled={syncingLive}
          >
            {syncingLive ? "Syncing Live Flights..." : "Sync Live Flights (Aviationstack)"}
          </button>
          <button
            type="button"
            className="btn btn-primary"
            onClick={handleGenerateAiFlights}
            disabled={generating}
          >
            {generating ? "Generating with Gemini..." : "Generate 8 Flights with Gemini AI"}
          </button>
        </div>
      </div>
      {error && <div className="alert alert-error">{error}</div>}
      {success && <div className="alert alert-success">{success}</div>}

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Create New Flight</h3>
        <form onSubmit={handleCreateFlight}>
          <div className="grid grid-4">
            <div className="form-group">
              <label htmlFor="flightNumber">Flight Number</label>
              <input
                id="flightNumber"
                value={form.flight_number}
                onChange={(e) => setForm({ ...form, flight_number: e.target.value })}
                placeholder="AV-505"
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="airlineId">Airline</label>
              <select
                id="airlineId"
                value={form.airline_id}
                onChange={(e) => setForm({ ...form, airline_id: e.target.value })}
                required
              >
                <option value="">Select Airline</option>
                {airlines.map((a) => (
                  <option key={a.airline_id} value={a.airline_id}>
                    {a.name} ({a.code})
                  </option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="aircraftId">Aircraft</label>
              <select
                id="aircraftId"
                value={form.aircraft_id}
                onChange={(e) => setForm({ ...form, aircraft_id: e.target.value })}
                required
              >
                <option value="">Select Aircraft</option>
                {aircraft.map((ac) => (
                  <option key={ac.aircraft_id} value={ac.aircraft_id}>
                    {ac.model} ({ac.registration_no})
                  </option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="baseFare">Base Fare (INR)</label>
              <input
                id="baseFare"
                type="number"
                min="1"
                value={form.base_fare}
                onChange={(e) => setForm({ ...form, base_fare: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="originId">Origin Airport</label>
              <select
                id="originId"
                value={form.origin_airport_id}
                onChange={(e) => setForm({ ...form, origin_airport_id: e.target.value })}
                required
              >
                <option value="">Select Origin</option>
                {airports.map((ap) => (
                  <option key={ap.airport_id} value={ap.airport_id}>
                    {ap.city} ({ap.iata_code})
                  </option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="destId">Destination Airport</label>
              <select
                id="destId"
                value={form.destination_airport_id}
                onChange={(e) => setForm({ ...form, destination_airport_id: e.target.value })}
                required
              >
                <option value="">Select Destination</option>
                {airports.map((ap) => (
                  <option key={ap.airport_id} value={ap.airport_id}>
                    {ap.city} ({ap.iata_code})
                  </option>
                ))}
              </select>
            </div>
            <div className="form-group">
              <label htmlFor="depTime">Departure (ISO)</label>
              <input
                id="depTime"
                type="datetime-local"
                value={form.departure_time}
                onChange={(e) => setForm({ ...form, departure_time: e.target.value })}
                required
              />
            </div>
            <div className="form-group">
              <label htmlFor="arrTime">Arrival (ISO)</label>
              <input
                id="arrTime"
                type="datetime-local"
                value={form.arrival_time}
                onChange={(e) => setForm({ ...form, arrival_time: e.target.value })}
                required
              />
            </div>
          </div>
          <button type="submit" className="btn btn-primary">
            Create Flight &amp; Generate Seat Inventory
          </button>
        </form>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Managed Flights ({flights.length})</h3>
        <div className="table-responsive">
        <table>
          <thead>
            <tr>
              <th>Flight</th>
              <th>Route</th>
              <th>Departure</th>
              <th>Base Fare</th>
              <th>Available</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {flights.map((f) => (
              <tr key={f.flight_id}>
                <td>{f.flight_number}</td>
                <td>
                  {f.origin_airport.iata_code} &rarr; {f.destination_airport.iata_code}
                </td>
                <td>{formatDateTime(f.departure_time)}</td>
                <td>{formatCurrency(f.base_fare)}</td>
                <td>{f.available_seats}</td>
                <td>
                  <select
                    aria-label={`Status for ${f.flight_number}`}
                    value={f.status}
                    onChange={(e) => handleStatusChange(f.flight_id, e.target.value)}
                  >
                    <option value="SCHEDULED">SCHEDULED</option>
                    <option value="BOARDING">BOARDING</option>
                    <option value="DELAYED">DELAYED</option>
                    <option value="DEPARTED">DEPARTED</option>
                    <option value="ARRIVED">ARRIVED</option>
                    <option value="CANCELLED">CANCELLED</option>
                  </select>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Recent Bookings ({bookings.length})</h3>
        <div className="table-responsive">
        <table>
          <thead>
            <tr>
              <th>Reference</th>
              <th>Flight</th>
              <th>Tickets</th>
              <th>Amount</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {bookings.map((b) => (
              <tr key={b.booking_id}>
                <td>{b.booking_reference}</td>
                <td>{b.flight_number || "-"}</td>
                <td>{b.tickets.length}</td>
                <td>{formatCurrency(b.total_amount)}</td>
                <td>{b.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>
      </div>
    </div>
  );
}
