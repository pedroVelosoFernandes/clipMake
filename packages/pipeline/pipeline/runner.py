from __future__ import annotations

from pipeline import store
from pipeline.models import JobStatus
from pipeline.stages import analyze, ingest, publish, render, track, transcribe


def run_job(job_id: str) -> None:
    """Full pipeline. Stops at AWAITING_REVIEW after analyze so the user can edit plans."""
    job = store.load(job_id)
    if job is None:
        raise ValueError(f"job {job_id} not found")

    try:
        store.set_status(job_id, JobStatus.INGESTING)
        media = ingest.run(job)

        store.set_status(job_id, JobStatus.TRANSCRIBING)
        transcript = transcribe.run(job_id, media)

        store.set_status(job_id, JobStatus.ANALYZING)
        job = store.load(job_id)
        assert job is not None
        job.plans = analyze.run(job, transcript)
        store.save(job)

        store.set_status(job_id, JobStatus.AWAITING_REVIEW)
    except Exception as exc:
        store.set_status(job_id, JobStatus.FAILED, error=str(exc))
        raise


def render_job(job_id: str) -> None:
    """Called after the user confirms/edits plans. Renders each ClipPlan."""
    job = store.load(job_id)
    if job is None:
        raise ValueError(f"job {job_id} not found")

    try:
        media = ingest.run(job)
        import json as _json
        from pipeline.models import Transcript
        from pipeline.paths import stage_path

        transcript = Transcript.model_validate_json(
            stage_path(job_id, "transcript.json").read_text()
        )

        store.set_status(job_id, JobStatus.TRACKING)
        tracks = {p.clip_id: track.run(job_id, media, p) if p.face_tracking else None for p in job.plans}

        store.set_status(job_id, JobStatus.RENDERING)
        clips = [render.run(job_id, media, p, transcript, tracks[p.clip_id]) for p in job.plans]

        store.set_status(job_id, JobStatus.PUBLISHING)
        job = store.load(job_id)
        assert job is not None
        job.outputs = [publish.run(job, c) for c in clips]
        store.save(job)

        store.set_status(job_id, JobStatus.DONE)
    except Exception as exc:
        store.set_status(job_id, JobStatus.FAILED, error=str(exc))
        raise
