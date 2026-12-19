from google import genai
from google.genai import errors
from src.providers.base import AIProvider, ProviderError


class GeminiProvider(AIProvider):
    """AIProvider implementation for Google Gemini."""

    def __init__(self, api_key: str, model: str):
        self._api_key = api_key
        self.model = model
        self.client = genai.Client(api_key=api_key)

    def _sanitize_message(self, message: str) -> str:
        if self._api_key and self._api_key in message:
            return message.replace(self._api_key, "[REDACTED]")
        return message

    def generate_text(self, prompt: str) -> str:
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
            )
        except errors.APIError as error:
            status_code = getattr(error, "code", None)
            retryable = status_code in (429, 503)
            raise ProviderError(
                self._sanitize_message(str(error)),
                provider="gemini",
                status_code=status_code,
                retryable=retryable,
            ) from error
        except Exception as error:
            raise ProviderError(
                self._sanitize_message(str(error)),
                provider="gemini",
                status_code=None,
                retryable=False,
            ) from error

        text = getattr(response, "text", None)
        if not text or not text.strip():
            raise ProviderError(
                "Gemini returned an empty response",
                provider="gemini",
                status_code=None,
                retryable=False,
            )

        return text.strip()
