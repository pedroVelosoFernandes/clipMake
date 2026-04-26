import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import {
  getJob,
  startRender,
  subscribe,
  updatePlans,
  type ClipPlan,
  type Job,
} from "../api";

export default function JobPage() {
  const { jobId } = useParams();
  const [job, setJob] = useState<Job | null>(null);

  useEffect(() => {
    if (!jobId) return;
    getJob(jobId).then(setJob).catch(console.error);
    const es = subscribe(jobId, (msg) => {
      try {
        const data = JSON.parse((msg as MessageEvent).data);
        if (data.id) setJob(data);
        else if (data.job_id) getJob(data.job_id).then(setJob);
      } catch (e) {
        console.error(e);
      }
    });
    return () => es.close();
  }, [jobId]);

  if (!job) return <div className="container">Loading…</div>;

  const onPlanChange = (idx: number, patch: Partial<ClipPlan>) => {
    setJob({ ...job, plans: job.plans.map((p, i) => (i === idx ? { ...p, ...patch } : p)) });
  };

  const onSave = async () => {
    if (!jobId) return;
    const updated = await updatePlans(jobId, job.plans);
    setJob(updated);
  };

  const onRender = async () => {
    if (!jobId) return;
    await onSave();
    const updated = await startRender(jobId);
    setJob(updated);
  };

  return (
    <div className="container">
      <h1>Job {job.id}</h1>
      <p>
        Status: <span className={`status status-${job.status}`}>{job.status}</span>
      </p>
      {job.error && <p className="error">{job.error}</p>}

      <h2>Clip plans ({job.plans.length})</h2>
      {job.plans.length === 0 && <p>No plans yet — waiting for analyze stage.</p>}
      {job.plans.map((p, idx) => (
        <div key={p.clip_id} className="plan">
          <label>
            Title
            <input
              value={p.title}
              onChange={(e) => onPlanChange(idx, { title: e.target.value })}
            />
          </label>
          <label>
            Window (s)
            <input
              type="number"
              value={p.source_window.start_s}
              onChange={(e) =>
                onPlanChange(idx, {
                  source_window: { ...p.source_window, start_s: Number(e.target.value) },
                })
              }
            />
            –
            <input
              type="number"
              value={p.source_window.end_s}
              onChange={(e) =>
                onPlanChange(idx, {
                  source_window: { ...p.source_window, end_s: Number(e.target.value) },
                })
              }
            />
          </label>
          <label>
            <input
              type="checkbox"
              checked={p.face_tracking}
              onChange={(e) => onPlanChange(idx, { face_tracking: e.target.checked })}
            />
            Face tracking
          </label>
          <label>
            <input
              type="checkbox"
              checked={p.subtitles.enabled}
              onChange={(e) =>
                onPlanChange(idx, { subtitles: { ...p.subtitles, enabled: e.target.checked } })
              }
            />
            Subtitles
          </label>
        </div>
      ))}

      {job.status === "awaiting_review" && (
        <div className="actions">
          <button onClick={onSave}>Save plans</button>
          <button onClick={onRender}>Render</button>
        </div>
      )}

      {job.outputs.length > 0 && (
        <>
          <h2>Outputs</h2>
          <ul>
            {job.outputs.map((o) => (
              <li key={o}>{o}</li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
