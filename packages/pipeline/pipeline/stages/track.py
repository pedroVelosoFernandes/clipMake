from __future__ import annotations

from pathlib import Path

from pipeline.models import ClipPlan, FaceTrack
from pipeline.paths import stage_path


def run(job_id: str, media_path: Path, plan: ClipPlan) -> FaceTrack:
    """Run MediaPipe face detection across plan.source_window, return per-frame boxes.

    Stub: returns empty track. Real impl opens the video window with OpenCV,
    runs MediaPipe FaceDetector, smooths bbox trajectory.
    """
    out = stage_path(job_id, f"track_{plan.clip_id}.json")
    track = FaceTrack(fps=0.0, boxes=[])
    out.write_text(track.model_dump_json())
    return track
