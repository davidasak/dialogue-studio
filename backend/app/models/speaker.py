import uuid

from sqlalchemy import Float, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Speaker(Base):
    __tablename__ = "speakers"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("projects.id"))

    display_name: Mapped[str] = mapped_column(String(100))
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    tts_provider: Mapped[str] = mapped_column(String(20), default="edge", server_default="edge")
    voice_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    voice_label: Mapped[str | None] = mapped_column(String(150), nullable=True)
    voice_gender: Mapped[str | None] = mapped_column(String(20), nullable=True)

    speaking_rate_percent: Mapped[int] = mapped_column(Integer, default=0)  # edge-tts rate, e.g. -10..+30
    pitch_percent: Mapped[int] = mapped_column(Integer, default=0)
    style: Mapped[str | None] = mapped_column(String(50), nullable=True)  # emotional delivery hint

    project: Mapped["Project"] = relationship(back_populates="speakers")
    segments: Mapped[list["Segment"]] = relationship(back_populates="speaker")
