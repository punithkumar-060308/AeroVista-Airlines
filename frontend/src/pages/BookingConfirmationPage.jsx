import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useParams } from "react-router-dom";
import { downloadEticketPdf, getBooking } from "../api/bookingApi";
import { getErrorMessage } from "../api/client";
import { LoadingState } from "../components/LoadingState";
import { formatCurrency, formatDateTime } from "../utils/format";

export function BookingConfirmationPage() {
  const { bookingId } = useParams();
  const [booking, setBooking] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getBooking(bookingId)
      .then(setBooking)
      .catch((err) => setError(getErrorMessage(err, "Unable to load booking confirmation.")))
      .finally(() => setLoading(false));
  }, [bookingId]);

  if (loading) {
    return (
      <div className="container">
        <LoadingState message="Loading booking confirmation..." />
      </div>
    );
  }

  if (error || !booking) {
    return (
      <div className="container">
        <div className="alert alert-error">{error || "Booking not found."}</div>
      </div>
    );
  }

  return (
    <div className="container">
      <div className="alert alert-success">
        <strong>Booking Confirmed!</strong> Your reference number is{" "}
        <strong>{booking.booking_reference}</strong>.
      </div>
      <div className="card">
        <h2 style={{ marginTop: 0 }}>Itinerary &amp; Tickets</h2>
        <p className="muted">
          Flight: <strong>{booking.flight_number}</strong> ({booking.origin_iata} &rarr;{" "}
          {booking.destination_iata})
          <br />
          Departure: {formatDateTime(booking.departure_time)}
          <br />
          Total Paid (Simulated): <strong>{formatCurrency(booking.total_amount)}</strong>
        </p>

        <div className="table-responsive">
        <table>
          <thead>
            <tr>
              <th>Ticket #</th>
              <th>Passenger</th>
              <th>Seat</th>
              <th>Class</th>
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
                <td>{t.cabin_class}</td>
                <td>{formatCurrency(t.fare)}</td>
                <td>
                  <span className="badge badge-success">{t.status}</span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        </div>

        <div style={{ display: "flex", gap: "0.75rem", marginTop: "1.25rem", flexWrap: "wrap" }}>
          <button
            type="button"
            className="btn btn-primary"
            onClick={() => downloadEticketPdf(booking.booking_id, booking.booking_reference)}
          >
            Download E-Ticket PDF
          </button>
          <Link
            to={`/pnr-status?pnr=${booking.booking_reference}`}
            className="btn btn-secondary"
          >
            Check PNR Status
          </Link>
          <Link to="/my-bookings" className="btn btn-secondary">
            View My Bookings
          </Link>
          <Link to="/" className="btn btn-secondary">
            Book Another Flight
          </Link>
        </div>
      </div>
    </div>
  );
}
