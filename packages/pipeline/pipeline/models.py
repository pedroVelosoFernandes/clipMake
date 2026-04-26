from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class InputKind(str, Enum):
    VIDEO = "video"
    TEXT = "text"


class JobStatus(str, Enum):
    QUEUED = "queued"
    INGESTING = "ingesting"
    TRANSCRIBING = "transcribing"
    ANALYZING = "analyzing"
    AWAITING_REVIEW = "awaiting_review"
    TRACKING = "tracking"
    RENDERING = "rendering"
    PUBLISHING = "publishing"
    DONE = "done"
    FAILED = "failed"


class OutputTarget(str, Enum):
    LOCAL = "local"
    S3 = "s3"


class CropStrategy(str, Enum):
    FACE_TRACK = "face_track"
    CENTER = "center"
    SMART = "smart"


class SubtitleStyle(BaseModel):
    enabled: bool = True
    font: str = "Inter"
    size_px: int = 56
    color: str = "#FFFFFF"
    stroke_color: str = "#000000"
    stroke_px: int = 4
    placement: Literal["top", "center", "bottom"] = "bottom"
    highlight_color: str | None = "#FFD400"
    max_chars_per_line: int = 24


class VoiceSettings(BaseModel):
    mode: Literal["none", "narrator", "character", "narrator_plus_character"] = "none"
    narrator_voice_id: str | None = None
    character_voice_id: str | None = None


class TimeRange(BaseModel):
    start_s: float
    end_s: float


class ClipPlan(BaseModel):
    """Contract between `analyze` and `render`. Editable by the user."""

    clip_id: str
    title: str
    hook: str | None = None
    source_window: TimeRange
    crop: CropStrategy = CropStrategy.FACE_TRACK
    subtitles: SubtitleStyle = Field(default_factory=SubtitleStyle)
    voice: VoiceSettings = Field(default_factory=VoiceSettings)
    face_tracking: bool = True
    use_ai_video: bool = False
    use_dopamine_broll: bool = False
    dopamine_broll_key: str | None = None
    score: float | None = None
    rationale: str | None = None


class JobSettings(BaseModel):
    output: OutputTarget = OutputTarget.LOCAL
    s3_bucket: str | None = None
    s3_prefix: str | None = None
    max_clips: int = 5
    target_duration_s: TimeRange = Field(
        default_factory=lambda: TimeRange(start_s=20, end_s=60)
    )


class JobInput(BaseModel):
    kind: InputKind
    source_path: str | None = None
    source_url: str | None = None
    text: str | None = None


class Job(BaseModel):
    id: str
    created_at: datetime
    updated_at: datetime
    status: JobStatus = JobStatus.QUEUED
    input: JobInput
    settings: JobSettings = Field(default_factory=JobSettings)
    plans: list[ClipPlan] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    error: str | None = None


class Word(BaseModel):
    start: float
    end: float
    text: str


class Transcript(BaseModel):
    language: str
    duration_s: float
    words: list[Word]


class FaceBox(BaseModel):
    t: float
    x: float
    y: float
    w: float
    h: float


class FaceTrack(BaseModel):
    fps: float
    boxes: list[FaceBox]
