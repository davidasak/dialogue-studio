"""Curated fallback voices per language so new speakers have a sensible default
before the user opens the Voice Library and picks explicitly."""

DEFAULT_VOICES: dict[str, list[tuple[str, str]]] = {
    "en": [("en-US-AriaNeural", "Female"), ("en-US-GuyNeural", "Male"), ("en-US-JennyNeural", "Female")],
    "ja": [("ja-JP-NanamiNeural", "Female"), ("ja-JP-KeitaNeural", "Male")],
    "fr": [("fr-FR-DeniseNeural", "Female"), ("fr-FR-HenriNeural", "Male")],
    "es": [("es-ES-ElviraNeural", "Female"), ("es-ES-AlvaroNeural", "Male")],
    "de": [("de-DE-KatjaNeural", "Female"), ("de-DE-ConradNeural", "Male")],
    "zh": [("zh-CN-XiaoxiaoNeural", "Female"), ("zh-CN-YunxiNeural", "Male")],
    "ko": [("ko-KR-SunHiNeural", "Female"), ("ko-KR-InJoonNeural", "Male")],
    "pt": [("pt-BR-FranciscaNeural", "Female"), ("pt-BR-AntonioNeural", "Male")],
    "ar": [("ar-SA-ZariyahNeural", "Female"), ("ar-SA-HamedNeural", "Male")],
}


def default_voice_for(language: str, index: int) -> tuple[str, str]:
    options = DEFAULT_VOICES.get(language) or DEFAULT_VOICES["en"]
    voice_id, gender = options[index % len(options)]
    return voice_id, gender
