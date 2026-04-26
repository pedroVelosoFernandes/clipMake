import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { createJob, listJobs, type Job } from "./api";

export default function App() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [uploading, setUploading] = useState(false);

  const refresh = () => listJobs().then(setJobs).catch(console.error);

  useEffect(() => {
    refresh();
    const t = setInterval(refresh, 3000);
    return () => clearInterval(t);
  }, []);

  const onFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (!f) return;
    setUploading(true);
    try {
      await createJob(f);
      await refresh();
    } finally {
      setUploading(false);
      e.target.value = "";
    }
  };

  return (
    <div className="container">
      <h1>ClipMake</h1>
      <section>
        <h2>Upload</h2>
        <input type="file" accept="video/*" disabled={uploading} onChange={onFile} />
        {uploading && <p>Uploading…</p>}
      </section>
      <section>
        <h2>Jobs</h2>
        <ul className="job-list">
          {jobs.map((j) => (
            <li key={j.id}>
              <Link to={`/jobs/${j.id}`}>
                <span className="job-id">{j.id}</span>
                <span className={`status status-${j.status}`}>{j.status}</span>
                <span className="job-date">{new Date(j.created_at).toLocaleString()}</span>
              </Link>
            </li>
          ))}
          {jobs.length === 0 && <li className="empty">No jobs yet.</li>}
        </ul>
      </section>
    </div>
  );
}
