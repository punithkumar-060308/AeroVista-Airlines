import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { cancelBooking, downloadEticketPdf, getBooking } from "../api/bookingApi";
import { getErrorMessage } from "../api/client";
import { LoadingState } from "../components/LoadingState";
import { formatCurrency, formatDateTime } from "../utils/format";

export function BookingDetailsPage() {
  const { bookingId } = useParams();
  const [booking, setBooking] = useState(null);
  const [reason, setReason] = useState("Change of travel plans");
  const [loading, setLoading] = useState(true);
  const [cancelling, setCancelling] = useState(false);
  const [error, setError] = useState("");
  const [successMsg, setSuccessMsg] = useState("");

  useEffect(() => {
    getBooking(bookingId)
      .then(setBooking)
      .catch((err) => setError(getErrorMessage(err, "Unable to load booking details.")))
      .finally(() => setLoading(false));
  }, [bookingId]);

  const handleCancel = async (e) => {
    e.preventDefault();
    setCancelling(true);
    setError("");
    setSuccessMsg("");
    try {
      const updated = await cancelBooking(bookingId, reason);
      setBooking(updated);
      setSuccessMsg("Booking cancelled and refund processed according to policy.");
    } catch (err) {
      setError(getErrorMessage(err, "Unable to cancel booking."));
    } finally {
      setCancelling(false);
    }
  };

  if (loading) {
    return (
      <div className="container">
        <LoadingState message="Loading booking details..." />
      </div>
    );
  }

  if (!booking) {
    return (
      <div className="container">
        <div className="alert alert-error">{error || "Booking not found."}</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="row-between" style={{ marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>
          PNR: <span className="mono">{booking.booking_reference}</span>
        </h2>
        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => downloadEticketPdf(booking.booking_id, booking.booking_reference)}
          >
            Download E-Ticket PDF
          </button>
          <Link to="/my-bookings" className="btn btn-secondary">
            Back to My Bookings
          </Link>
          <Link to="/" className="btn btn-secondary">
            &larr; Back to Menu
          </Link>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {successMsg && <div className="alert alert-success">{successMsg}</div>}

      <div className="card">
        <p>
          <strong>Status:</strong>{" "}
          <span
            className={`badge ${
              booking.status === "CONFIRMED" ? "badge-success" : "badge-danger"
            }`}
          >
            {booking.status}
          </span>
        </p>
        <p>
          <strong>Flight:</strong> {booking.flight_number} ({booking.origin_iata} &rarr;{" "}
          {booking.destination_iata})
        </p>
        <p>
          <strong>Departure:</strong> {formatDateTime(booking.departure_time)}
        </p>
        <p>
          <strong>Total Amount:</strong> {formatCurrency(booking.total_amount)}
        </p>

        <h3>Tickets</h3>
        <div className="table-responsive">
        <table>
          <thead>
            <tr>
              <th>Ticket #</th>
              <th>Passenger</th>
              <th>Seat</th>
              <th>Fare</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {booking.tickets.map((t) => (
              <tr key={t.ticket_id}>
                <td>{t.ticket_number}</td>
                <td>{t.passenger_name}</td>
                <td>{t.seat_number}</td>
                <td>{formatCurrency(t.fare)}</td>
                <td>{t.status}</td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>
      </div>

      {booking.cancellation && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Cancellation Record</h3>
          <p className="muted">
            Cancelled on: {formatDateTime(booking.cancellation.cancellation_date)}
            <br />
            Reason: {booking.cancellation.reason}
            <br />
            Refund Amount: <strong>{formatCurrency(booking.cancellation.refund_amount)}</strong> (
            {booking.cancellation.status})
          </p>
        </div>
      )}

      {booking.status !== "CANCELLED" && (
        <form className="card" onSubmit={handleCancel}>
          <h3 style={{ marginTop: 0 }}>Cancel Booking</h3>
          <p className="muted">
            Cancellations made at least 24 hours before departure receive an 80% refund and release
            seats back to inventory.
          </p>
          <div className="form-group">
            <label htmlFor="cancelReason">Reason</label>
            <input
              id="cancelReason"
              type="text"
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              required
            />
          </div>
          <button type="submit" className="btn btn-danger" disabled={cancelling}>
            {cancelling ? "Cancelling..." : "Cancel Booking"}
          </button>
        </form>
      )}
    </div>
  );
}
