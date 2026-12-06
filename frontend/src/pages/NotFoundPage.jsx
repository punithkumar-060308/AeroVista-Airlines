import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <div className="container">
      <div className="card">
        <h2 style={{ marginTop: 0 }}>404 &mdash; Page Not Found</h2>
        <p className="muted">The page you requested does not exist.</p>
        <Link to="/" className="btn btn-primary">
          Return Home
        </Link>
      </div>
    </div>
  );
}
