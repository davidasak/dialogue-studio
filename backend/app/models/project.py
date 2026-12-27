import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(200), default="Untitled Dialogue")
    original_script: Mapped[str] = mapped_column(Text, default="")

    audio_language: Mapped[str] = mapped_column(String(10), default="ja")
    subtitle_language: Mapped[str] = mapped_column(String(10), default="en")
    mode: Mapped[str] = mapped_column(String(20), default="translate")  # translate | preserve

    pause_ms: Mapped[int] = mapped_column(Integer, default=400)
    include_speaker_names: Mapped[bool] = mapped_column(Boolean, default=True)

    final_audio_mp3_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    final_audio_wav_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    final_srt_path: Mapped[str | None] = mapped_column(String(500), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow
    )

    speakers: Mapped[list["Speaker"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Speaker.order_index"
    )
    segments: Mapped[list["Segment"]] = relationship(
        back_populates="project", cascade="all, delete-orphan", order_by="Segment.order_index"
    )
    jobs: Mapped[list["GenerationJob"]] = relationship(back_populates="project", cascade="all, delete-orphan")
