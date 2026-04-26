from __future__ import annotations

from pathlib import Path

from pipeline.models import Job, OutputTarget


def run(job: Job, clip_path: Path) -> str:
    """Return a user-facing location for the rendered clip.

    Local: absolute path. S3: s3://bucket/prefix/key (upload via boto3).
    """
    if job.settings.output is OutputTarget.LOCAL:
        return str(clip_path.resolve())
    raise NotImplementedError("S3 publish not implemented in v1 skeleton")
