import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api";

export default function Dashboard() {
  const [jobs, setJobs] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    api.jobs().then((r) => setJobs(r.data)).catch((e) => setError(e.message));
  }, []);

  return (
    <>
      <div className="row" style={{ justifyContent: "space-between" }}>
        <div>
          <h1>Grading jobs</h1>
          <p className="lead">Upload a class set, wait for draft grades, then review and approve.</p>
        </div>
        <Link to="/jobs/new">
          <button className="accent">New job</button>
        </Link>
      </div>
      {error && <p className="error">{error}</p>}
      <div className="grid cards">
        {jobs.map((j) => (
          <Link key={j.id} to={`/jobs/${j.id}`} style={{ textDecoration: "none" }}>
            <div className="card">
              <div className={`badge ${j.status}`}>{j.status.replaceAll("_", " ")}</div>
              <h2 style={{ marginTop: 12 }}>{j.label || "Untitled job"}</h2>
              <p className="lead">
                {j.submission_count} submissions · {j.flagged_count} flagged
              </p>
              <p className="lead">{j.progress?.percent_complete || 0}% complete</p>
            </div>
          </Link>
        ))}
        {!jobs.length && <div className="card">No jobs yet. Create an assignment, then start a grading job.</div>}
      </div>
    </>
  );
}
