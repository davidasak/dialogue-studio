from app.services.tts.base import TTSError, TTSProvider, VoiceInfo
from app.services.tts.edge_tts_provider import EdgeTTSProvider
from app.services.tts.elevenlabs_provider import ElevenLabsProvider

DEFAULT_TTS_PROVIDER = "edge"

tts_providers: dict[str, TTSProvider] = {
    "edge": EdgeTTSProvider(),
    "elevenlabs": ElevenLabsProvider(),
}


def get_tts_provider(name: str | None) -> TTSProvider:
    return tts_providers.get(name or DEFAULT_TTS_PROVIDER, tts_providers[DEFAULT_TTS_PROVIDER])


__all__ = [
    "TTSError",
    "TTSProvider",
    "VoiceInfo",
    "EdgeTTSProvider",
    "ElevenLabsProvider",
    "DEFAULT_TTS_PROVIDER",
    "tts_providers",
    "get_tts_provider",
]
