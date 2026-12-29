import uuid

from pydantic import BaseModel


class SpeakerOut(BaseModel):
    id: uuid.UUID
    display_name: str
    order_index: int
    tts_provider: str
    voice_id: str | None
    voice_label: str | None
    voice_gender: str | None
    speaking_rate_percent: int
    pitch_percent: int
    style: str | None

    class Config:
        from_attributes = True


class SpeakerUpdate(BaseModel):
    display_name: str | None = None
    tts_provider: str | None = None
    voice_id: str | None = None
    voice_label: str | None = None
    voice_gender: str | None = None
    speaking_rate_percent: int | None = None
    pitch_percent: int | None = None
    style: str | None = None


class SpeakerCreate(BaseModel):
    display_name: str
