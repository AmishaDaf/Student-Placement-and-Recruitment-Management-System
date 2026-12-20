import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getHealth } from "../services/api.js";

export default function HealthPage() {
  const [health, setHealth] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    getHealth()
      .then((result) => {
        if (active) {
          setHealth(result);
        }
      })
      .catch((requestError) => {
        if (active) {
          setError(requestError.message);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  return (
    <main className="page-shell">
      <section className="health-card" aria-labelledby="page-title">
        <p className="eyebrow">Project foundation</p>
        <h1 id="page-title">Student Placement Management</h1>
        <p className="intro">
          Frontend and backend connection status for the development setup.
        </p>

        <dl className="health-result" aria-live="polite">
          <div>
            <dt>Application</dt>
            <dd data-state={health?.application ?? (error ? "error" : "loading")}>
              {health?.application ?? (error ? "unavailable" : "checking...")}
            </dd>
          </div>
          <div>
            <dt>Database</dt>
            <dd data-state={health?.database ?? (error ? "error" : "loading")}>
              {health?.database ?? (error ? "unknown" : "checking...")}
            </dd>
          </div>
        </dl>

        {error && <p className="health-error" role="alert">{error}</p>}
        <nav className="health-nav" aria-label="Account actions">
          <Link className="button button-primary" to="/register">Student registration</Link>
          <Link className="button button-secondary" to="/login">Student login</Link>
          <Link className="health-admin-link" to="/admin/login">Administrator login</Link>
        </nav>
      </section>
    </main>
  );
}
