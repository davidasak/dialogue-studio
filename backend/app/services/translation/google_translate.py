import time

from deep_translator import GoogleTranslator

from app.services.translation.base import TranslationProvider

MAX_ATTEMPTS = 2
BASE_DELAY_SECONDS = 1.5


class TranslationError(Exception):
    pass


class GoogleTranslateProvider(TranslationProvider):
    """Free, unofficial Google Translate backend via deep-translator. No API key.

    The free endpoint enforces a strict per-second rate limit, so transient
    "too many requests" errors are retried with exponential backoff before
    surfacing a real failure.
    """

    def translate(self, text: str, target_language: str, source_language: str = "auto") -> str:
        if not text.strip():
            return text

        last_error: Exception | None = None
        for attempt in range(MAX_ATTEMPTS):
            try:
                translator = GoogleTranslator(source=source_language, target=target_language)
                return translator.translate(text)
            except Exception as exc:
                last_error = exc
                if "too many requests" in str(exc).lower() and attempt < MAX_ATTEMPTS - 1:
                    time.sleep(BASE_DELAY_SECONDS * (2**attempt))
                    continue
                raise TranslationError(f"Translation failed: {exc}") from exc

        raise TranslationError(f"Translation failed: {last_error}")
