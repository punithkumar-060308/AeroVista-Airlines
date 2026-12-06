import { formatCurrency, formatDateTime } from "../utils/format";

export function BookingSummary({ flight, selectedSeats }) {
  const estimatedTotal = selectedSeats.reduce((sum, s) => sum + Number(s.fare), 0);

  return (
    <div className="card">
      <h3 style={{ marginTop: 0 }}>Booking Summary</h3>
      {flight && (
        <p className="muted">
          <strong>{flight.flight_number}</strong> &bull; {flight.origin_airport.iata_code} &rarr;{" "}
          {flight.destination_airport.iata_code}
          <br />
          Departure: {formatDateTime(flight.departure_time)}
        </p>
      )}
      {selectedSeats.length === 0 ? (
        <p className="muted">Select at least one available seat to continue.</p>
      ) : (
        <>
          <ul style={{ paddingLeft: "1.1rem" }}>
            {selectedSeats.map((s) => (
              <li key={s.flight_seat_id}>
                Seat <strong>{s.seat_number}</strong> ({s.cabin_class}) &mdash;{" "}
                {formatCurrency(s.fare)}
              </li>
            ))}
          </ul>
          <hr style={{ borderColor: "var(--border)", borderTop: "none" }} />
          <div className="row-between">
            <strong>Estimated Total</strong>
            <strong>{formatCurrency(estimatedTotal)}</strong>
          </div>
          <p className="muted" style={{ fontSize: "0.8rem", marginBottom: 0 }}>
            Final fare and seat availability are verified on the server upon confirmation.
          </p>
        </>
      )}
    </div>
  );
}
