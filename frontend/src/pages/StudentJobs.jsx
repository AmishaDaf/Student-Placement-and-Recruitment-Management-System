import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import StudentNavigation from "../components/StudentNavigation.jsx";
import { getStudentJobs } from "../services/api.js";

export default function StudentJobs() {
  const [jobs, setJobs] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    getStudentJobs()
      .then((result) => setJobs(result.data.jobs))
      .catch((requestError) => setError(requestError.message));
  }, []);

  return (
    <main className="student-layout">
      <StudentNavigation />
      <div className="student-content">
        <div className="profile-heading"><div><p className="eyebrow">Opportunities</p><h1>Job openings</h1></div></div>
        {error && <p className="notice notice-error" role="alert">{error}</p>}
        {!error && jobs.length === 0 && <p className="status-message">No active jobs are currently available.</p>}
        <section className="job-grid">
          {jobs.map((job) => (
            <article className="job-card" key={job.id}>
              <div className="job-card-heading"><div><p className="job-company">{job.company_name}</p><h2>{job.job_title}</h2></div></div>
              <p>{job.job_location} · {job.employment_type}</p>
              {job.salary_package && <p>Package: {job.salary_package}</p>}
              <p className={job.eligibility.final_result ? "eligibility eligible" : "eligibility ineligible"}>
                {job.eligibility.final_result ? "Eligible" : "Not eligible"} · {job.eligibility.final_status === "approved" ? "Manually approved" : job.eligibility.final_status === "rejected" ? "Manually rejected" : "Automatic result"}
              </p>
              {job.already_applied && <p className="status-pill status-approved">Already applied</p>}
              <Link className="button button-primary" to={`/student/jobs/${job.id}`}>View details</Link>
            </article>
          ))}
        </section>
      </div>
    </main>
  );
}
