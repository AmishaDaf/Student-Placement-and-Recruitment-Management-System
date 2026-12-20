import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import StudentNavigation from "../components/StudentNavigation.jsx";
import { getStudentDashboard } from "../services/api.js";

export default function StudentDashboard() {
  const [dashboard, setDashboard] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getStudentDashboard()
      .then((result) => {
        if (active) setDashboard(result.data);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      });
    return () => { active = false; };
  }, []);

  return (
    <main className="student-layout">
      <StudentNavigation />
      <div className="student-content">
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        <section className="welcome-row">
          <div>
            <p className="eyebrow">Student dashboard</p>
            <h1>Welcome, {dashboard?.student.name || "Student"}</h1>
          </div>
        </section>
        <section className="dashboard-grid">
          <article className="metric-card metric-primary">
            <p>Profile completion</p>
            <strong>{dashboard?.profile_completion_percentage ?? 0}%</strong>
            <div className="progress-track" aria-label={`${dashboard?.profile_completion_percentage ?? 0}% complete`}>
              <span style={{ width: `${dashboard?.profile_completion_percentage ?? 0}%` }} />
            </div>
          </article>
          <article className="metric-card">
            <p>Available jobs</p>
            <strong>{dashboard?.available_jobs ?? 0}</strong>
            <small>Job management is not active in this step.</small>
          </article>
          <article className="metric-card">
            <p>Applications</p>
            <strong>{dashboard?.application_statistics?.total ?? 0}</strong>
            <small>
              Pending {dashboard?.application_statistics?.pending ?? 0} · Reviewing {dashboard?.application_statistics?.reviewing ?? 0} · Selected {dashboard?.application_statistics?.selected ?? 0} · Rejected {dashboard?.application_statistics?.rejected ?? 0}
            </small>
          </article>
          <article className="metric-card">
            <p>Companies applied</p>
            <strong>{dashboard?.companies_applied ?? 0}</strong>
            <small>Application tracking is not active in this step.</small>
          </article>
        </section>
        <section className="quick-links">
          <h2>Quick links</h2>
          <div>
            <Link className="quick-link" to="/student/profile">View or edit profile</Link>
            <Link className="quick-link" to="/student/jobs">Browse job openings</Link>
            <Link className="quick-link" to="/student/applications">My applications</Link>
            <Link className="quick-link" to="/student/profile#resume">Upload or replace resume</Link>
          </div>
        </section>
      </div>
    </main>
  );
}
