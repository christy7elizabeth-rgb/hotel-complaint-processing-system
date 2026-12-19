from abc import ABC, abstractmethod
from typing import Optional


class ProviderError(Exception):
    """Exception raised by AI providers."""

    def __init__(
        self,
        message: str,
        provider: str,
        status_code: Optional[int] = None,
        retryable: bool = False,
    ):
        super().__init__(message)
        self.provider = provider
        self.status_code = status_code
        self.retryable = retryable


class AIProvider(ABC):
    """Abstract base class for AI providers."""

    @abstractmethod
    def generate_text(self, prompt: str) -> str:
        """Generate a text response for the given prompt."""
        raise NotImplementedError
