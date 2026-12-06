import { formatCurrency } from "../utils/format";

export function SeatMap({ seats, selectedIds, onToggleSeat }) {
  // Group seats by row number (e.g. "1A" -> row "1", col "A")
  const rowsMap = new Map();
  for (const seat of seats) {
    const match = seat.seat_number.match(/^(\d+)([A-Za-z]+)$/);
    const rowNum = match ? match[1] : "1";
    const colLetter = match ? match[2].toUpperCase() : seat.seat_number;
    if (!rowsMap.has(rowNum)) {
      rowsMap.set(rowNum, { rowNum, cabinClass: seat.cabin_class, cols: {} });
    }
    rowsMap.get(rowNum).cols[colLetter] = seat;
  }

  const rows = Array.from(rowsMap.values()).sort(
    (a, b) => Number(a.rowNum) - Number(b.rowNum)
  );
  const leftCols = ["A", "B", "C"];
  const rightCols = ["D", "E", "F"];

  const renderSeatButton = (seat, colLetter) => {
    if (!seat) {
      return <div key={`empty-${colLetter}`} className="seat-empty" aria-hidden="true" />;
    }
    const isBooked = seat.status !== "AVAILABLE";
    const isSelected = selectedIds.includes(seat.flight_seat_id);
    const stateClass = isBooked ? "booked" : isSelected ? "selected" : "available";
    const statusLabel = isBooked ? "Booked" : isSelected ? "Selected" : "Available";
    const positionHint =
      colLetter === "A" || colLetter === "F"
        ? "Window"
        : colLetter === "C" || colLetter === "D"
        ? "Aisle"
        : "Middle";

    return (
      <button
        key={seat.flight_seat_id}
        type="button"
        disabled={isBooked}
        onClick={() => onToggleSeat(seat)}
        className={`seat-btn ${stateClass} ${seat.cabin_class === "BUSINESS" ? "seat-biz" : ""}`}
        title={`Seat ${seat.seat_number} (${seat.cabin_class} • ${positionHint}) — ${formatCurrency(seat.fare)}`}
        aria-label={`Seat ${seat.seat_number}, ${seat.cabin_class}, ${positionHint}, ${statusLabel}, ${formatCurrency(seat.fare)}`}
      >
        <div className="seat-num">{seat.seat_number}</div>
        <div className="seat-meta">{seat.cabin_class === "BUSINESS" ? "BIZ" : "ECO"}</div>
        <div className="seat-status">{statusLabel}</div>
      </button>
    );
  };

  return (
    <div>
      <div style={{ display: "flex", gap: "0.75rem", marginBottom: "1rem", flexWrap: "wrap" }}>
        <span className="badge" style={{ background: "#eef2ff", color: "#3730a3" }}>
          Available
        </span>
        <span className="badge badge-success">Selected</span>
        <span className="badge" style={{ background: "#e2e8f0", color: "#64748b" }}>
          Booked
        </span>
        <span className="badge" style={{ background: "#fef3c7", color: "#b45309" }}>
          Row 1: Business Class
        </span>
      </div>

      <div className="aircraft-wrapper" role="group" aria-label="Aircraft seat map">
        <div className="aircraft-nose" aria-hidden="true">
          <div className="cockpit-glass" />
          <span>COCKPIT</span>
        </div>

        <div className="aircraft-fuselage">
          <div className="wing wing-left" aria-hidden="true">
            WING
          </div>
          <div className="wing wing-right" aria-hidden="true">
            WING
          </div>

          <div className="cabin-header">
            <div className="cabin-col-group">
              <span>A<small>Win</small></span>
              <span>B<small>Mid</small></span>
              <span>C<small>Aisle</small></span>
            </div>
            <div className="cabin-aisle-label">AISLE</div>
            <div className="cabin-col-group">
              <span>D<small>Aisle</small></span>
              <span>E<small>Mid</small></span>
              <span>F<small>Win</small></span>
            </div>
          </div>

          {rows.map((row, idx) => {
            const prevCabin = idx > 0 ? rows[idx - 1].cabinClass : null;
            const showCabinBanner = idx === 0 || row.cabinClass !== prevCabin;

            return (
              <div key={row.rowNum}>
                {showCabinBanner && (
                  <div className="cabin-divider">
                    <span>{row.cabinClass} CLASS</span>
                  </div>
                )}
                <div className="cabin-row">
                  <div className="cabin-col-group">
                    {leftCols.map((col) => renderSeatButton(row.cols[col], col))}
                  </div>
                  <div className="cabin-row-num" aria-hidden="true">
                    {row.rowNum}
                  </div>
                  <div className="cabin-col-group">
                    {rightCols.map((col) => renderSeatButton(row.cols[col], col))}
                  </div>
                </div>
              </div>
            );
          })}
        </div>

        <div className="aircraft-tail" aria-hidden="true">
          <span>EXIT / REAR GALLEY</span>
        </div>
      </div>
    </div>
  );
}
