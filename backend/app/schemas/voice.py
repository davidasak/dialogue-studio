from pydantic import BaseModel


class VoiceOut(BaseModel):
    voice_id: str
    label: str
    gender: str
    language: str
    locale: str


class VoicePreviewRequest(BaseModel):
    text: str
    voice_id: str
    rate_percent: int = 0
    pitch_percent: int = 0
