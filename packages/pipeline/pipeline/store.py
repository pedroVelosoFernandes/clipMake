from __future__ import annotations

import json
import os
from datetime import datetime

import redis

from pipeline.models import Job, JobStatus

_REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379/0")
_client: redis.Redis | None = None


def client() -> redis.Redis:
    global _client
    if _client is None:
        _client = redis.from_url(_REDIS_URL, decode_responses=True)
    return _client


def _key(job_id: str) -> str:
    return f"job:{job_id}"


def save(job: Job) -> None:
    job.updated_at = datetime.utcnow()
    client().set(_key(job.id), job.model_dump_json())


def load(job_id: str) -> Job | None:
    raw = client().get(_key(job_id))
    return Job.model_validate_json(raw) if raw else None


def list_ids() -> list[str]:
    return [k.removeprefix("job:") for k in client().scan_iter(match="job:*")]


def publish_progress(job_id: str, status: JobStatus, detail: dict | None = None) -> None:
    payload = {"job_id": job_id, "status": status.value, "detail": detail or {}}
    client().publish(f"progress:{job_id}", json.dumps(payload))


def set_status(job_id: str, status: JobStatus, error: str | None = None) -> None:
    job = load(job_id)
    if job is None:
        return
    job.status = status
    if error:
        job.error = error
    save(job)
    publish_progress(job_id, status, {"error": error} if error else None)
