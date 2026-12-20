import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  getAdminApplications,
  getAdminJobs,
  getPendingStudents,
} from "../services/api.js";

const initialMetrics = {
  pendingStudents: 0,
  activeJobs: 0,
  totalJobs: 0,
  applications: 0,
  pendingApplications: 0,
};

const dashboardLinks = [
  {
    to: "/admin/students",
    mark: "S",
    title: "Review registrations",
    description: "Approve or reject student registrations and review their details.",
    action: "Manage students",
  },
  {
    to: "/admin/jobs",
    mark: "J",
    title: "Manage opportunities",
    description: "Create and update job listings, or change their availability.",
    action: "Manage jobs",
  },
  {
    to: "/admin/applications",
    mark: "A",
    title: "Track applications",
    description: "Review student applications and manage their status and feedback.",
    action: "Review applications",
  },
];

export default function AdminDashboard() {
  const [metrics, setMetrics] = useState(initialMetrics);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [studentsResult, jobsResult, applicationsResult] = await Promise.all([
        getPendingStudents(),
        getAdminJobs(),
        getAdminApplications(),
      ]);
      const jobs = jobsResult.data.jobs;
      const applications = applicationsResult.data.applications;

      setMetrics({
        pendingStudents: studentsResult.data.students.length,
        activeJobs: jobs.filter((job) => job.status === "active").length,
        totalJobs: jobs.length,
        applications: applications.length,
        pendingApplications: applications.filter(
          (application) => application.status === "Pending",
        ).length,
      });
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  const cards = [
    {
      label: "Pending students",
      value: metrics.pendingStudents,
      note: "Registrations awaiting review",
      to: "/admin/students",
      mark: "S",
    },
    {
      label: "Active jobs",
      value: metrics.activeJobs,
      note: `${metrics.totalJobs} total job listings`,
      to: "/admin/jobs",
      mark: "J",
    },
    {
      label: "Applications",
      value: metrics.applications,
      note: `${metrics.pendingApplications} awaiting review`,
      to: "/admin/applications",
      mark: "A",
    },
  ];

  return (
    <main className="admin-page admin-dashboard">
      <header className="admin-dashboard-heading">
        <div>
          <p className="eyebrow">OVERVIEW</p>
          <h1>Dashboard</h1>
          <p className="admin-dashboard-subtitle">
            A clear view of student registrations, job listings, and applications.
          </p>
        </div>
        <button
          className="button button-secondary"
          type="button"
          onClick={loadDashboard}
          disabled={loading}
        >
          {loading ? "Refreshing..." : "Refresh"}
        </button>
      </header>

      {error && <p className="notice notice-error" role="alert">{error}</p>}

      <section className="admin-metrics" aria-label="Placement overview">
        {cards.map((card) => (
          <Link className="admin-metric-card" key={card.label} to={card.to}>
            <span className="admin-metric-mark" aria-hidden="true">{card.mark}</span>
            <span className="admin-metric-label">{card.label}</span>
            <strong>{loading ? "—" : card.value}</strong>
            <span className="admin-metric-note">{card.note}</span>
          </Link>
        ))}
      </section>

      <section className="admin-dashboard-section">
        <div className="admin-section-heading">
          <div>
            <p className="eyebrow">QUICK ACCESS</p>
            <h2>Manage your workspace</h2>
          </div>
        </div>
        <div className="admin-quick-links">
          {dashboardLinks.map((item) => (
            <article className="admin-quick-card" key={item.to}>
              <span className="admin-quick-mark" aria-hidden="true">{item.mark}</span>
              <h3>{item.title}</h3>
              <p>{item.description}</p>
              <Link className="admin-quick-link" to={item.to}>
                {item.action}<span aria-hidden="true">→</span>
              </Link>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
