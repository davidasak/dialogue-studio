from app.services.translation.base import TranslationProvider
from app.services.translation.google_translate import TranslationError


class FallbackTranslationProvider(TranslationProvider):
    """Tries each free provider in order; only raises if all of them fail."""

    def __init__(self, providers: list[TranslationProvider]):
        self._providers = providers

    def translate(self, text: str, target_language: str, source_language: str = "auto") -> str:
        last_error: Exception | None = None
        for provider in self._providers:
            try:
                return provider.translate(text, target_language, source_language)
            except Exception as exc:
                last_error = exc
                continue
        raise TranslationError(f"All translation providers failed: {last_error}")
