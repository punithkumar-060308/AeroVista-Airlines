export function LoadingState({ message = "Loading..." }) {
  return (
    <div
      className="card"
      role="status"
      aria-live="polite"
      style={{ display: "flex", alignItems: "center", gap: "0.85rem" }}
    >
      <div className="spinner" aria-hidden="true" />
      <p className="muted" style={{ margin: 0 }}>
        {message}
      </p>
    </div>
  );
}
