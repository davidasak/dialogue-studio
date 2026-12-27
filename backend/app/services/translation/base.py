from abc import ABC, abstractmethod


class TranslationProvider(ABC):
    """Swappable translation backend. Concrete impls must be free of side effects
    other than the network call itself, so providers can be hot-swapped."""

    @abstractmethod
    def translate(self, text: str, target_language: str, source_language: str = "auto") -> str:
        raise NotImplementedError
