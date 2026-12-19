import unittest
from types import SimpleNamespace
from unittest.mock import patch, MagicMock
from anthropic import APIError
from src.providers.base import ProviderError
from src.providers.anthropic_provider import AnthropicProvider


class TestAnthropicProvider(unittest.TestCase):
    @patch("src.providers.anthropic_provider.Anthropic")
    def test_client_initialization(self, mock_anthropic_cls):
        provider = AnthropicProvider(api_key="sk-ant-123", model="claude-3-5-sonnet-latest")
        mock_anthropic_cls.assert_called_once_with(api_key="sk-ant-123")
        self.assertEqual(provider.model, "claude-3-5-sonnet-latest")

    @patch("src.providers.anthropic_provider.Anthropic")
    def test_model_and_prompt_forwarding_and_success(self, mock_anthropic_cls):
        mock_client = mock_anthropic_cls.return_value
        mock_client.messages.create.return_value = SimpleNamespace(
            content=[SimpleNamespace(text="  Hello guest  ")]
        )

        provider = AnthropicProvider(api_key="sk-ant-123", model="claude-3-5-sonnet-latest")
        result = provider.generate_text("Write a reply")

        mock_client.messages.create.assert_called_once_with(
            model="claude-3-5-sonnet-latest",
            max_tokens=1024,
            messages=[{"role": "user", "content": "Write a reply"}],
        )
        self.assertEqual(result, "Hello guest")

    @patch("src.providers.anthropic_provider.Anthropic")
    def test_multiple_text_blocks(self, mock_anthropic_cls):
        mock_client = mock_anthropic_cls.return_value
        mock_client.messages.create.return_value = SimpleNamespace(
            content=[
                SimpleNamespace(text="Hello "),
                SimpleNamespace(text="guest!"),
            ]
        )

        provider = AnthropicProvider(api_key="sk-ant-123", model="claude-3-5-sonnet-latest")
        result = provider.generate_text("Prompt")
        self.assertEqual(result, "Hello guest!")

    @patch("src.providers.anthropic_provider.Anthropic")
    def test_empty_or_missing_content_raises_provider_error(self, mock_anthropic_cls):
        mock_client = mock_anthropic_cls.return_value
        provider = AnthropicProvider(api_key="sk-ant-123", model="claude-3-5-sonnet-latest")

        bad_responses = [
            SimpleNamespace(content=[]),
            SimpleNamespace(content=None),
            SimpleNamespace(content=[SimpleNamespace(text="")]),
            SimpleNamespace(content=[SimpleNamespace(text="   ")]),
            SimpleNamespace(content=[SimpleNamespace(text=None)]),
        ]

        for bad_resp in bad_responses:
            mock_client.messages.create.return_value = bad_resp
            with self.assertRaises(ProviderError) as ctx:
                provider.generate_text("Prompt")
            self.assertEqual(ctx.exception.provider, "anthropic")
            self.assertFalse(ctx.exception.retryable)

    @patch("src.providers.anthropic_provider.Anthropic")
    def test_429_and_503_errors_are_retryable(self, mock_anthropic_cls):
        mock_client = mock_anthropic_cls.return_value
        provider = AnthropicProvider(api_key="sk-ant-123", model="claude-3-5-sonnet-latest")

        for code in (429, 503):
            err = APIError("Temporary error", request=MagicMock(), body=None)
            err.status_code = code
            mock_client.messages.create.side_effect = err
            with self.assertRaises(ProviderError) as ctx:
                provider.generate_text("Prompt")
            self.assertEqual(ctx.exception.provider, "anthropic")
            self.assertEqual(ctx.exception.status_code, code)
            self.assertTrue(ctx.exception.retryable)

    @patch("src.providers.anthropic_provider.Anthropic")
    def test_other_api_errors_are_not_retryable(self, mock_anthropic_cls):
        mock_client = mock_anthropic_cls.return_value
        provider = AnthropicProvider(api_key="sk-ant-123", model="claude-3-5-sonnet-latest")

        err = APIError("Bad request", request=MagicMock(), body=None)
        err.status_code = 400
        mock_client.messages.create.side_effect = err
        with self.assertRaises(ProviderError) as ctx:
            provider.generate_text("Prompt")
        self.assertEqual(ctx.exception.provider, "anthropic")
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertFalse(ctx.exception.retryable)

    @patch("src.providers.anthropic_provider.Anthropic")
    def test_api_key_never_appears_in_error_messages(self, mock_anthropic_cls):
        mock_client = mock_anthropic_cls.return_value
        secret = "sk-ant-SecretTestKey999"
        provider = AnthropicProvider(api_key=secret, model="claude-3-5-sonnet-latest")

        err = APIError(f"Invalid key {secret}", request=MagicMock(), body=None)
        err.status_code = 401
        mock_client.messages.create.side_effect = err
        with self.assertRaises(ProviderError) as ctx:
            provider.generate_text("Prompt")
        self.assertNotIn(secret, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
