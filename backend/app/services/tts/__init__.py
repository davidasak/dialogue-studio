from app.services.tts.base import TTSProvider, VoiceInfo
from app.services.tts.edge_tts_provider import EdgeTTSProvider

tts_provider: TTSProvider = EdgeTTSProvider()

__all__ = ["TTSProvider", "VoiceInfo", "EdgeTTSProvider", "tts_provider"]
