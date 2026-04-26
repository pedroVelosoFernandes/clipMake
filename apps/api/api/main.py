from __future__ import annotations

import os
import uuid
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from pipeline import store
from pipeline.models import (
    ClipPlan,
    InputKind,
    Job,
    JobInput,
    JobSettings,
    JobStatus,
)
from pipeline.worker import get_queue

UPLOAD_DIR = Path(os.environ.get("CLIPMAKE_UPLOAD_DIR", "data/uploads")).resolve()
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="ClipMake API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("CORS_ORIGINS", "http://localhost:5173").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.post("/jobs", response_model=Job)
async def create_job(
    file: UploadFile = File(...),
    settings_json: str = Form("{}"),
) -> Job:
    """Type A entry: upload a video, enqueue analysis."""
    job_id = uuid.uuid4().hex[:12]
    dest = UPLOAD_DIR / f"{job_id}_{file.filename}"
    with dest.open("wb") as out:
        while chunk := await file.read(1 << 20):
            out.write(chunk)

    settings = JobSettings.model_validate_json(settings_json) if settings_json else JobSettings()
    now = datetime.utcnow()
    job = Job(
        id=job_id,
        created_at=now,
        updated_at=now,
        status=JobStatus.QUEUED,
        input=JobInput(kind=InputKind.VIDEO, source_path=str(dest)),
        settings=settings,
    )
    store.save(job)
    get_queue().enqueue("pipeline.runner.run_job", job_id, job_timeout=3600)
    return job


@app.get("/jobs", response_model=list[Job])
def list_jobs() -> list[Job]:
    jobs = [store.load(jid) for jid in store.list_ids()]
    return sorted([j for j in jobs if j is not None], key=lambda j: j.created_at, reverse=True)


@app.get("/jobs/{job_id}", response_model=Job)
def get_job(job_id: str) -> Job:
    job = store.load(job_id)
    if job is None:
        raise HTTPException(404, "job not found")
    return job


@app.put("/jobs/{job_id}/plans", response_model=Job)
def update_plans(job_id: str, plans: list[ClipPlan]) -> Job:
    job = store.load(job_id)
    if job is None:
        raise HTTPException(404, "job not found")
    if job.status is not JobStatus.AWAITING_REVIEW:
        raise HTTPException(409, f"job is {job.status.value}, cannot edit plans")
    job.plans = plans
    store.save(job)
    return job


@app.post("/jobs/{job_id}/render", response_model=Job)
def start_render(job_id: str) -> Job:
    job = store.load(job_id)
    if job is None:
        raise HTTPException(404, "job not found")
    if job.status is not JobStatus.AWAITING_REVIEW:
        raise HTTPException(409, f"job is {job.status.value}, cannot render")
    if not job.plans:
        raise HTTPException(400, "no plans to render")
    get_queue().enqueue("pipeline.runner.render_job", job_id, job_timeout=3600)
    return job


@app.get("/jobs/{job_id}/events")
async def job_events(job_id: str):
    """SSE stream of progress events for a job."""
    pubsub = store.client().pubsub()
    pubsub.subscribe(f"progress:{job_id}")

    async def gen():
        job = store.load(job_id)
        if job is not None:
            yield {"event": "snapshot", "data": job.model_dump_json()}
        for msg in pubsub.listen():
            if msg.get("type") != "message":
                continue
            yield {"event": "progress", "data": msg["data"]}

    return EventSourceResponse(gen())
