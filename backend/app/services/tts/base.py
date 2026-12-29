from abc import ABC, abstractmethod
from dataclasses import dataclass


class TTSError(Exception):
    pass


@dataclass
class VoiceInfo:
    voice_id: str
    label: str
    gender: str
    language: str  # e.g. "ja", "en"
    locale: str  # e.g. "ja-JP"


class TTSProvider(ABC):
    """Swappable text-to-speech backend."""

    @abstractmethod
    async def synthesize(
        self,
        text: str,
        voice_id: str,
        rate_percent: int = 0,
        pitch_percent: int = 0,
    ) -> bytes:
        """Return MP3 audio bytes for the given text."""
        raise NotImplementedError

    @abstractmethod
    async def list_voices(self) -> list[VoiceInfo]:
        raise NotImplementedError

    @property
    def configured(self) -> bool:
        """Whether this provider has what it needs (e.g. an API key) to run."""
        return True
