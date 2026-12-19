from openai import OpenAI, APIError
from src.providers.base import AIProvider, ProviderError


class DeepSeekProvider(AIProvider):
    """AIProvider implementation for DeepSeek."""

    def __init__(self, api_key: str, model: str):
        self._api_key = api_key
        self.model = model
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com",
        )

    def _sanitize_message(self, message: str) -> str:
        if self._api_key and self._api_key in message:
            return message.replace(self._api_key, "[REDACTED]")
        return message

    def generate_text(self, prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
            )
        except APIError as error:
            status_code = getattr(error, "status_code", None)
            retryable = status_code in (429, 503)
            raise ProviderError(
                self._sanitize_message(str(error)),
                provider="deepseek",
                status_code=status_code,
                retryable=retryable,
            ) from error
        except Exception as error:
            raise ProviderError(
                self._sanitize_message(str(error)),
                provider="deepseek",
                status_code=None,
                retryable=False,
            ) from error

        choices = getattr(response, "choices", None)
        if not choices:
            raise ProviderError(
                "DeepSeek returned no choices",
                provider="deepseek",
                status_code=None,
                retryable=False,
            )

        message = getattr(choices[0], "message", None)
        content = getattr(message, "content", None) if message is not None else None
        if not content or not content.strip():
            raise ProviderError(
                "DeepSeek returned an empty response",
                provider="deepseek",
                status_code=None,
                retryable=False,
            )

        return content.strip()
