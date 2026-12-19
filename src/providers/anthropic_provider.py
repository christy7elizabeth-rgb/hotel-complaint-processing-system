from anthropic import Anthropic, APIError
from src.providers.base import AIProvider, ProviderError


class AnthropicProvider(AIProvider):
    """AIProvider implementation for Anthropic (Claude)."""

    def __init__(self, api_key: str, model: str):
        self._api_key = api_key
        self.model = model
        self.client = Anthropic(api_key=api_key)

    def _sanitize_message(self, message: str) -> str:
        if self._api_key and self._api_key in message:
            return message.replace(self._api_key, "[REDACTED]")
        return message

    def generate_text(self, prompt: str) -> str:
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                messages=[{"role": "user", "content": prompt}],
            )
        except APIError as error:
            status_code = getattr(error, "status_code", None)
            retryable = status_code in (429, 503)
            raise ProviderError(
                self._sanitize_message(str(error)),
                provider="anthropic",
                status_code=status_code,
                retryable=retryable,
            ) from error
        except Exception as error:
            raise ProviderError(
                self._sanitize_message(str(error)),
                provider="anthropic",
                status_code=None,
                retryable=False,
            ) from error

        content_blocks = getattr(response, "content", None)
        if not content_blocks:
            raise ProviderError(
                "Anthropic returned no content blocks",
                provider="anthropic",
                status_code=None,
                retryable=False,
            )

        texts = [
            block.text
            for block in content_blocks
            if getattr(block, "text", None)
        ]
        combined = "".join(texts).strip()
        if not combined:
            raise ProviderError(
                "Anthropic returned an empty response",
                provider="anthropic",
                status_code=None,
                retryable=False,
            )

        return combined
