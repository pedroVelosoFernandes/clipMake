from __future__ import annotations

import os
from pathlib import Path

DATA_ROOT = Path(os.environ.get("CLIPMAKE_DATA_ROOT", "data")).resolve()


def job_dir(job_id: str) -> Path:
    p = DATA_ROOT / "jobs" / job_id
    p.mkdir(parents=True, exist_ok=True)
    return p


def stage_path(job_id: str, name: str) -> Path:
    return job_dir(job_id) / name
