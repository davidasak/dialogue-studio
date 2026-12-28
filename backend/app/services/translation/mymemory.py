import time

from deep_translator import MyMemoryTranslator
from deep_translator.constants import BASE_URLS
from langdetect import LangDetectException, detect

from app.services.translation.base import TranslationProvider
from app.services.translation.google_translate import TranslationError

# deep-translator hardcodes MyMemory's base URL over plain HTTP; the API
# itself serves HTTPS too, which is what most outbound network policies allow.
BASE_URLS["MYMEMORY"] = BASE_URLS["MYMEMORY"].replace("http://", "https://")

MAX_ATTEMPTS = 3
BASE_DELAY_SECONDS = 2.0

# MyMemory needs locale-flavored codes and does not support "auto" detection.
_LOCALE = {
    "en": "en-GB",
    "ja": "ja-JP",
    "fr": "fr-FR",
    "es": "es-ES",
    "de": "de-DE",
    "zh": "zh-CN",
    "zh-cn": "zh-CN",
    "ko": "ko-KR",
    "pt": "pt-PT",
    "ar": "ar-SA",
}


def _to_locale(code: str) -> str:
    key = code.lower()
    return _LOCALE.get(key, _LOCALE["en"])


def _detect_source(text: str) -> str:
    try:
        return _to_locale(detect(text))
    except LangDetectException:
        return _LOCALE["en"]


class MyMemoryProvider(TranslationProvider):
    """Free MyMemory translation backend via deep-translator. No API key.

    Used as a fallback when the primary provider is unavailable. Unlike Google's
    endpoint it requires an explicit source language, so "auto" is resolved with
    local language detection first.
    """

    def translate(self, text: str, target_language: str, source_language: str = "auto") -> str:
        if not text.strip():
            return text

        source = _detect_source(text) if source_language == "auto" else _to_locale(source_language)
        target = _to_locale(target_language)
        if source == target:
            return text

        last_error: Exception | None = None
        for attempt in range(MAX_ATTEMPTS):
            try:
                return MyMemoryTranslator(source=source, target=target).translate(text)
            except Exception as exc:
                last_error = exc
                if attempt < MAX_ATTEMPTS - 1:
                    time.sleep(BASE_DELAY_SECONDS * (2**attempt))
                    continue
                raise TranslationError(f"Translation failed: {exc}") from exc

        raise TranslationError(f"Translation failed: {last_error}")
