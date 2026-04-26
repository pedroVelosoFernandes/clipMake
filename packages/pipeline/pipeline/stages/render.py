from __future__ import annotations

from pathlib import Path

from pipeline.models import ClipPlan, FaceTrack, Transcript
from pipeline.paths import stage_path


def run(
    job_id: str,
    media_path: Path,
    plan: ClipPlan,
    transcript: Transcript,
    face_track: FaceTrack | None,
) -> Path:
    """Render one 9:16 vertical clip with subtitles and face-tracked crop.

    Stub: writes a placeholder file. Real impl builds an ffmpeg filter graph:
      trim -> crop (following face_track) -> scale 1080x1920 -> subtitles (ASS)
      -> audio passthrough -> libx264/aac mp4.
    """
    out = stage_path(job_id, f"clip_{plan.clip_id}.mp4")
    out.touch()
    return out
