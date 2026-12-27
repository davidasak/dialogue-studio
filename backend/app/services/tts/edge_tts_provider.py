import edge_tts

from app.services.tts.base import TTSProvider, VoiceInfo


class TTSError(Exception):
    pass


def _signed_percent(value: int) -> str:
    return f"+{value}%" if value >= 0 else f"{value}%"


def _signed_hz(value: int) -> str:
    return f"+{value}Hz" if value >= 0 else f"{value}Hz"


class EdgeTTSProvider(TTSProvider):
    """Free TTS backed by Microsoft Edge's neural voices (no API key)."""

    async def synthesize(
        self,
        text: str,
        voice_id: str,
        rate_percent: int = 0,
        pitch_percent: int = 0,
    ) -> bytes:
        if not text.strip():
            raise TTSError("Cannot synthesize empty text")
        try:
            communicate = edge_tts.Communicate(
                text,
                voice_id,
                rate=_signed_percent(rate_percent),
                pitch=_signed_hz(pitch_percent),
            )
            chunks = bytearray()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    chunks.extend(chunk["data"])
            if not chunks:
                raise TTSError(f"No audio returned for voice '{voice_id}'")
            return bytes(chunks)
        except TTSError:
            raise
        except Exception as exc:
            raise TTSError(f"Speech synthesis failed: {exc}") from exc

    async def list_voices(self) -> list[VoiceInfo]:
        raw_voices = await edge_tts.list_voices()
        voices: list[VoiceInfo] = []
        for v in raw_voices:
            locale = v.get("Locale", "")
            language = locale.split("-")[0] if locale else ""
            voices.append(
                VoiceInfo(
                    voice_id=v["ShortName"],
                    label=v.get("FriendlyName", v["ShortName"]),
                    gender=v.get("Gender", "Unknown"),
                    language=language,
                    locale=locale,
                )
            )
        return voices
