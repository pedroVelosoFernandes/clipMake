from __future__ import annotations

from pathlib import Path

from pipeline.models import Transcript
from pipeline.paths import stage_path


def run(job_id: str, media_path: Path) -> Transcript:
    """Transcribe with faster-whisper, return word-level timestamps.

    Stub: returns empty transcript. Real impl will load a WhisperModel once per worker.
    """
    out = stage_path(job_id, "transcript.json")
    transcript = Transcript(language="en", duration_s=0.0, words=[])
    out.write_text(transcript.model_dump_json())
    return transcript
