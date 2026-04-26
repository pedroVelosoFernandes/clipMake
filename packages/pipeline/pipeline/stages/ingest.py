from __future__ import annotations

from pathlib import Path

from pipeline.models import Job
from pipeline.paths import stage_path


def run(job: Job) -> Path:
    """Resolve the input into a local media file, return its path.

    v1: expects job.input.source_path to be a local file already uploaded by the API.
    Future: download from URL, extract audio track separately, probe with ffprobe.
    """
    if job.input.source_path is None:
        raise NotImplementedError("URL ingest not implemented in v1")
    src = Path(job.input.source_path)
    if not src.exists():
        raise FileNotFoundError(src)
    target = stage_path(job.id, "source" + src.suffix)
    if not target.exists():
        target.symlink_to(src.resolve())
    return target
