import { useCallback, useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { createBooking } from "../api/bookingApi";
import { getErrorCode, getErrorMessage } from "../api/client";
import { getFlight, getFlightSeats } from "../api/flightApi";
import { BookingSummary } from "../components/BookingSummary";
import { LoadingState } from "../components/LoadingState";
import { SeatMap } from "../components/SeatMap";
import { useAuth } from "../context/AuthContext";

export function SeatSelectionPage() {
  const { flightId } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();

  const [flight, setFlight] = useState(null);
  const [seats, setSeats] = useState([]);
  const [selectedSeats, setSelectedSeats] = useState([]);
  const [passengerNames, setPassengerNames] = useState({});
  const [paymentMethod, setPaymentMethod] = useState("SIMULATED_CARD");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const loadData = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [flightData, seatData] = await Promise.all([
        getFlight(flightId),
        getFlightSeats(flightId),
      ]);
      setFlight(flightData);
      setSeats(seatData);
    } catch (err) {
      setError(getErrorMessage(err, "Unable to load seat inventory."));
    } finally {
      setLoading(false);
    }
  }, [flightId]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  const handleToggleSeat = (seat) => {
    setSelectedSeats((prev) => {
      const exists = prev.some((s) => s.flight_seat_id === seat.flight_seat_id);
      if (exists) {
        return prev.filter((s) => s.flight_seat_id !== seat.flight_seat_id);
      }
      if (prev.length >= 6) {
        setError("You can select up to 6 seats per booking.");
        return prev;
      }
      setError("");
      setPassengerNames((names) => ({
        ...names,
        [seat.flight_seat_id]: names[seat.flight_seat_id] || user?.name || "",
      }));
      return [...prev, seat];
    });
  };

  const handleConfirmBooking = async (e) => {
    e.preventDefault();
    if (selectedSeats.length === 0) {
      setError("Please select at least one available seat.");
      return;
    }
    for (const seat of selectedSeats) {
      if (!(passengerNames[seat.flight_seat_id] || "").trim()) {
        setError(`Please enter passenger name for seat ${seat.seat_number}.`);
        return;
      }
    }

    setSubmitting(true);
    setError("");
    try {
      const booking = await createBooking({
        flight_id: Number(flightId),
        seats: selectedSeats.map((s) => ({
          flight_seat_id: s.flight_seat_id,
          passenger_name: passengerNames[s.flight_seat_id].trim(),
        })),
        payment_method: paymentMethod,
      });
      navigate(`/booking/${booking.booking_id}/confirmation`, { replace: true });
    } catch (err) {
      if (getErrorCode(err) === "SEAT_UNAVAILABLE") {
        setSelectedSeats([]);
        await loadData();
      }
      setError(getErrorMessage(err, "Booking failed."));
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="container">
        <LoadingState message="Loading real-time seat inventory..." />
      </div>
    );
  }

  return (
    <div className="container">
      <div className="row-between" style={{ marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>Select Seats</h2>
        <Link to="/" className="btn btn-secondary">
          &larr; Back to Menu
        </Link>
      </div>
      {error && <div className="alert alert-error">{error}</div>}
      <div className="grid grid-2">
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Cabin Layout</h3>
          <SeatMap
            seats={seats}
            selectedIds={selectedSeats.map((s) => s.flight_seat_id)}
            onToggleSeat={handleToggleSeat}
          />
        </div>

        <div>
          <BookingSummary flight={flight} selectedSeats={selectedSeats} />
          <form className="card" onSubmit={handleConfirmBooking}>
            <h3 style={{ marginTop: 0 }}>Passenger &amp; Simulated Payment</h3>
            <div className="alert alert-info">
              <strong>Simulated Payment Mode:</strong> No real card numbers or banking credentials
              are collected.
            </div>
            {selectedSeats.map((seat) => (
              <div className="form-group" key={seat.flight_seat_id}>
                <label htmlFor={`pax-${seat.flight_seat_id}`}>
                  Passenger Name (Seat {seat.seat_number})
                </label>
                <input
                  id={`pax-${seat.flight_seat_id}`}
                  type="text"
                  value={passengerNames[seat.flight_seat_id] || ""}
                  onChange={(e) =>
                    setPassengerNames((prev) => ({
                      ...prev,
                      [seat.flight_seat_id]: e.target.value,
                    }))
                  }
                  required
                />
              </div>
            ))}

            <div className="form-group">
              <label htmlFor="paymentMethod">Simulated Payment Method</label>
              <select
                id="paymentMethod"
                value={paymentMethod}
                onChange={(e) => setPaymentMethod(e.target.value)}
              >
                <option value="SIMULATED_CARD">Simulated Card</option>
                <option value="SIMULATED_UPI">Simulated UPI</option>
                <option value="SIMULATED_NETBANKING">Simulated NetBanking</option>
              </select>
            </div>

            <button
              type="submit"
              className="btn btn-primary"
              disabled={submitting || selectedSeats.length === 0}
            >
              {submitting ? "Confirming Booking..." : "Confirm & Pay (Simulated)"}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
