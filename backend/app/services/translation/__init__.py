from app.services.translation.base import TranslationProvider
from app.services.translation.fallback import FallbackTranslationProvider
from app.services.translation.google_translate import GoogleTranslateProvider
from app.services.translation.mymemory import MyMemoryProvider

translation_provider: TranslationProvider = FallbackTranslationProvider(
    [GoogleTranslateProvider(), MyMemoryProvider()]
)

__all__ = [
    "TranslationProvider",
    "GoogleTranslateProvider",
    "MyMemoryProvider",
    "FallbackTranslationProvider",
    "translation_provider",
]
