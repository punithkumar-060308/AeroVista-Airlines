import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { listMyBookings } from "../api/bookingApi";
import { getErrorMessage } from "../api/client";
import { LoadingState } from "../components/LoadingState";
import { formatCurrency, formatDateTime } from "../utils/format";

export function MyBookingsPage() {
  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    listMyBookings()
      .then(setBookings)
      .catch((err) => setError(getErrorMessage(err, "Unable to fetch your bookings.")))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="container">
        <LoadingState message="Loading booking history..." />
      </div>
    );
  }

  return (
    <div className="container">
      <div className="row-between" style={{ marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>My Bookings</h2>
        <Link to="/" className="btn btn-secondary">
          &larr; Back to Menu
        </Link>
      </div>
      {error && <div className="alert alert-error">{error}</div>}
      {!error && bookings.length === 0 && (
        <div className="card">
          <p className="muted">You have not made any reservations yet.</p>
          <Link to="/flights" className="btn btn-primary">
            Search Flights
          </Link>
        </div>
      )}
      {bookings.map((b) => (
        <div className="card" key={b.booking_id}>
          <div className="row-between">
            <div>
              <h3 style={{ margin: "0 0 0.25rem" }}>
                {b.booking_reference} &bull; {b.flight_number || "Flight"}
              </h3>
              <p className="muted" style={{ margin: 0 }}>
                Booked: {formatDateTime(b.booking_date)} &bull; {b.tickets.length} ticket(s)
              </p>
            </div>
            <div style={{ textAlign: "right" }}>
              <span
                className={`badge ${
                  b.status === "CONFIRMED"
                    ? "badge-success"
                    : b.status === "CANCELLED"
                    ? "badge-danger"
                    : "badge-warning"
                }`}
              >
                {b.status}
              </span>
              <div style={{ fontWeight: 700, margin: "0.35rem 0" }}>
                {formatCurrency(b.total_amount)}
              </div>
              <Link to={`/my-bookings/${b.booking_id}`} className="btn btn-secondary">
                View Details
              </Link>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
