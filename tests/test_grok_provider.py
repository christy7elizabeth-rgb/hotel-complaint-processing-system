import unittest
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
from openai import APIError
from src.providers.base import ProviderError
from src.providers.grok_provider import GrokProvider


class TestGrokProvider(unittest.TestCase):
    @patch("src.providers.grok_provider.OpenAI")
    def test_client_initialization_with_xai_base_url(self, mock_openai_cls):
        provider = GrokProvider(api_key="xai-test-123", model="grok-3-mini")
        mock_openai_cls.assert_called_once_with(
            api_key="xai-test-123",
            base_url="https://api.x.ai/v1",
        )
        self.assertEqual(provider.model, "grok-3-mini")

    @patch("src.providers.grok_provider.OpenAI")
    def test_model_and_prompt_forwarding_and_success(self, mock_openai_cls):
        mock_client = mock_openai_cls.return_value
        mock_client.chat.completions.create.return_value = SimpleNamespace(
            choices=[SimpleNamespace(message=SimpleNamespace(content="  Hello guest  "))]
        )

        provider = GrokProvider(api_key="xai-test-123", model="grok-3-mini")
        result = provider.generate_text("Write a reply")

        mock_client.chat.completions.create.assert_called_once_with(
            model="grok-3-mini",
            messages=[{"role": "user", "content": "Write a reply"}],
        )
        self.assertEqual(result, "Hello guest")

    @patch("src.providers.grok_provider.OpenAI")
    def test_empty_or_missing_response_raises_provider_error(self, mock_openai_cls):
        mock_client = mock_openai_cls.return_value
        provider = GrokProvider(api_key="xai-test-123", model="grok-3-mini")

        bad_responses = [
            SimpleNamespace(choices=[]),
            SimpleNamespace(choices=None),
            SimpleNamespace(choices=[SimpleNamespace(message=None)]),
            SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=""))]),
            SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="   "))]),
            SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=None))]),
        ]

        for bad_resp in bad_responses:
            mock_client.chat.completions.create.return_value = bad_resp
            with self.assertRaises(ProviderError) as ctx:
                provider.generate_text("Prompt")
            self.assertEqual(ctx.exception.provider, "grok")
            self.assertFalse(ctx.exception.retryable)

    @patch("src.providers.grok_provider.OpenAI")
    def test_429_and_503_errors_are_retryable(self, mock_openai_cls):
        mock_client = mock_openai_cls.return_value
        provider = GrokProvider(api_key="xai-test-123", model="grok-3-mini")

        for code in (429, 503):
            err = APIError("Temporary error", request=MagicMock(), body=None)
            err.status_code = code
            mock_client.chat.completions.create.side_effect = err
            with self.assertRaises(ProviderError) as ctx:
                provider.generate_text("Prompt")
            self.assertEqual(ctx.exception.provider, "grok")
            self.assertEqual(ctx.exception.status_code, code)
            self.assertTrue(ctx.exception.retryable)

    @patch("src.providers.grok_provider.OpenAI")
    def test_other_api_errors_are_not_retryable(self, mock_openai_cls):
        mock_client = mock_openai_cls.return_value
        provider = GrokProvider(api_key="xai-test-123", model="grok-3-mini")

        err = APIError("Bad request", request=MagicMock(), body=None)
        err.status_code = 400
        mock_client.chat.completions.create.side_effect = err
        with self.assertRaises(ProviderError) as ctx:
            provider.generate_text("Prompt")
        self.assertEqual(ctx.exception.provider, "grok")
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertFalse(ctx.exception.retryable)

    @patch("src.providers.grok_provider.OpenAI")
    def test_api_key_never_appears_in_error_messages(self, mock_openai_cls):
        mock_client = mock_openai_cls.return_value
        secret = "xai-SecretTestKey999"
        provider = GrokProvider(api_key=secret, model="grok-3-mini")

        err = APIError(f"Invalid key {secret}", request=MagicMock(), body=None)
        err.status_code = 401
        mock_client.chat.completions.create.side_effect = err
        with self.assertRaises(ProviderError) as ctx:
            provider.generate_text("Prompt")
        self.assertNotIn(secret, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
