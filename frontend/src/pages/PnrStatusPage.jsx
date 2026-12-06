import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { checkPnrStatus } from "../api/bookingApi";
import { getErrorMessage } from "../api/client";
import { LoadingState } from "../components/LoadingState";
import { formatDateTime } from "../utils/format";

export function PnrStatusPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialPnr = searchParams.get("pnr") || "";
  const [pnrInput, setPnrInput] = useState(initialPnr);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const lookup = async (pnrValue) => {
    const clean = pnrValue.trim();
    if (!clean) {
      setError("Please enter a PNR / Booking Reference (e.g., ARS-C6452103).");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const data = await checkPnrStatus(clean);
      setResult(data);
    } catch (err) {
      setError(getErrorMessage(err, "PNR not found."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (initialPnr) {
      lookup(initialPnr);
    }
  }, [initialPnr]);

  const handleSubmit = (e) => {
    e.preventDefault();
    setSearchParams(pnrInput.trim() ? { pnr: pnrInput.trim().toUpperCase() } : {});
  };

  return (
    <div className="container" style={{ maxWidth: 820 }}>
      <div className="row-between" style={{ marginBottom: "1rem" }}>
        <h2 style={{ margin: 0 }}>PNR Status Enquiry</h2>
        <Link to="/" className="btn btn-secondary">
          &larr; Back to Menu
        </Link>
      </div>

      <form className="card" onSubmit={handleSubmit}>
        <p className="muted" style={{ marginTop: 0 }}>
          Enter your 12-character AeroVista PNR / Booking Reference (like <span className="mono">ARS-XXXXXXXX</span>)
          to check current reservation &amp; seat status.
        </p>
        <div style={{ display: "flex", gap: "0.75rem", flexWrap: "wrap" }}>
          <input
            type="text"
            className="mono"
            placeholder="e.g. ARS-C6452103"
            value={pnrInput}
            onChange={(e) => setPnrInput(e.target.value)}
            style={{ flex: 1, minWidth: 220, textTransform: "uppercase" }}
            required
          />
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? "Checking..." : "Check PNR Status"}
          </button>
        </div>
      </form>

      {loading && <LoadingState message="Fetching live PNR status..." />}
      {error && <div className="alert alert-error">{error}</div>}

      {result && (
        <div className="card">
          <div className="row-between" style={{ marginBottom: "1rem" }}>
            <div>
              <div className="muted" style={{ fontSize: "0.82rem" }}>
                PNR NUMBER
              </div>
              <h3 className="mono" style={{ margin: 0, fontSize: "1.4rem" }}>
                {result.pnr}
              </h3>
            </div>
            <span
              className={`badge ${
                result.booking_status === "CONFIRMED" ? "badge-success" : "badge-danger"
              }`}
              style={{ fontSize: "0.9rem", padding: "0.35rem 0.9rem" }}
            >
              {result.booking_status}
            </span>
          </div>

          <div className="grid grid-2" style={{ marginBottom: "1rem" }}>
            <div>
              <strong>Flight:</strong>{" "}
              <span className="mono">{result.flight_number || "-"}</span> (
              {result.flight_status || "-"})
              <br />
              <strong>Route:</strong> {result.origin_iata || "-"} &rarr;{" "}
              {result.destination_iata || "-"}
            </div>
            <div>
              <strong>Departure:</strong> {formatDateTime(result.departure_time)}
              <br />
              <strong>Arrival:</strong> {formatDateTime(result.arrival_time)}
            </div>
          </div>

          <h3>Passenger Seat Status</h3>
          <div className="table-responsive">
            <table>
              <thead>
                <tr>
                  <th>Ticket #</th>
                  <th>Seat</th>
                  <th>Cabin Class</th>
                  <th>Current Status</th>
                </tr>
              </thead>
              <tbody>
                {result.tickets.map((t) => (
                  <tr key={t.ticket_number}>
                    <td className="mono">{t.ticket_number}</td>
                    <td className="mono">
                      <strong>{t.seat_number}</strong>
                    </td>
                    <td>{t.cabin_class}</td>
                    <td>
                      <span
                        className={`badge ${
                          t.status === "ACTIVE" ? "badge-success" : "badge-danger"
                        }`}
                      >
                        {t.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
