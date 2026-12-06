import { useState } from "react";

export function SearchForm({ airports = [], initialValues = {}, onSearch }) {
  const [origin, setOrigin] = useState(initialValues.origin || "");
  const [destination, setDestination] = useState(initialValues.destination || "");
  const [travelDate, setTravelDate] = useState(initialValues.travel_date || "");
  const [passengers, setPassengers] = useState(initialValues.passengers || 1);
  const [error, setError] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    setError("");
    if (origin && destination && origin === destination) {
      setError("Origin and destination airports must be different.");
      return;
    }
    if (passengers < 1 || passengers > 6) {
      setError("Passenger count must be between 1 and 6.");
      return;
    }
    onSearch({
      origin,
      destination,
      travel_date: travelDate,
      passengers: Number(passengers),
    });
  };

  return (
    <form className="card" onSubmit={handleSubmit}>
      {error && <div className="alert alert-error">{error}</div>}
      <div className="grid grid-4">
        <div className="form-group">
          <label htmlFor="origin">Origin</label>
          <select id="origin" value={origin} onChange={(e) => setOrigin(e.target.value)}>
            <option value="">All Origins</option>
            {airports.map((a) => (
              <option key={a.airport_id} value={a.iata_code}>
                {a.city} ({a.iata_code})
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="destination">Destination</label>
          <select
            id="destination"
            value={destination}
            onChange={(e) => setDestination(e.target.value)}
          >
            <option value="">All Destinations</option>
            {airports.map((a) => (
              <option key={a.airport_id} value={a.iata_code}>
                {a.city} ({a.iata_code})
              </option>
            ))}
          </select>
        </div>

        <div className="form-group">
          <label htmlFor="travelDate">Travel Date</label>
          <input
            id="travelDate"
            type="date"
            value={travelDate}
            onChange={(e) => setTravelDate(e.target.value)}
          />
        </div>

        <div className="form-group">
          <label htmlFor="passengers">Passengers</label>
          <input
            id="passengers"
            type="number"
            min={1}
            max={6}
            value={passengers}
            onChange={(e) => setPassengers(e.target.value)}
          />
        </div>
      </div>
      <button type="submit" className="btn btn-primary">
        Search Flights
      </button>
    </form>
  );
}
