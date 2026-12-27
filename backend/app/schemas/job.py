import uuid

from pydantic import BaseModel


class GenerationJobOut(BaseModel):
    id: uuid.UUID
    status: str
    total_segments: int
    completed_segments: int
    error_message: str | None

    class Config:
        from_attributes = True
