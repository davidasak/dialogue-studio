import uuid
from datetime import datetime

from pydantic import BaseModel

from app.schemas.segment import SegmentOut
from app.schemas.speaker import SpeakerOut


class ProjectCreate(BaseModel):
    title: str = "Untitled Dialogue"
    original_script: str


class ProjectSettingsUpdate(BaseModel):
    title: str | None = None
    audio_language: str | None = None
    subtitle_language: str | None = None
    mode: str | None = None
    pause_ms: int | None = None
    include_speaker_names: bool | None = None


class ProjectSummary(BaseModel):
    id: uuid.UUID
    title: str
    audio_language: str
    subtitle_language: str
    mode: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectOut(ProjectSummary):
    original_script: str
    pause_ms: int
    include_speaker_names: bool
    final_audio_mp3_path: str | None
    final_audio_wav_path: str | None
    final_srt_path: str | None
    speakers: list[SpeakerOut]
    segments: list[SegmentOut]

    class Config:
        from_attributes = True
