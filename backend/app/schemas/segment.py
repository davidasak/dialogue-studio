import uuid

from pydantic import BaseModel


class SegmentOut(BaseModel):
    id: uuid.UUID
    speaker_id: uuid.UUID
    order_index: int
    original_text: str
    translated_text: str | None
    duration_ms: int | None
    status: str
    error_message: str | None

    class Config:
        from_attributes = True


class SegmentUpdate(BaseModel):
    speaker_id: uuid.UUID | None = None
    original_text: str | None = None
