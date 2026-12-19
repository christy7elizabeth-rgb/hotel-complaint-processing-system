import unittest
from types import SimpleNamespace
from unittest.mock import patch
from google.genai import errors
from src.providers.base import ProviderError
from src.providers.gemini import GeminiProvider


class TestGeminiProvider(unittest.TestCase):
    @patch("src.providers.gemini.genai.Client")
    def test_client_initialization(self, mock_client_cls):
        provider = GeminiProvider(api_key="secret-key-123", model="gemini-3.5-flash-lite")
        mock_client_cls.assert_called_once_with(api_key="secret-key-123")
        self.assertEqual(provider.model, "gemini-3.5-flash-lite")

    @patch("src.providers.gemini.genai.Client")
    def test_model_and_prompt_forwarding_and_success(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        mock_client.models.generate_content.return_value = SimpleNamespace(text="  Hello guest  ")

        provider = GeminiProvider(api_key="secret-key-123", model="gemini-3.5-flash-lite")
        result = provider.generate_text("Write a reply")

        mock_client.models.generate_content.assert_called_once_with(
            model="gemini-3.5-flash-lite",
            contents="Write a reply",
        )
        self.assertEqual(result, "Hello guest")

    @patch("src.providers.gemini.genai.Client")
    def test_empty_or_none_response_raises_provider_error(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        provider = GeminiProvider(api_key="secret-key-123", model="gemini-3.5-flash-lite")

        for bad_text in ["", "   ", None]:
            mock_client.models.generate_content.return_value = SimpleNamespace(text=bad_text)
            with self.assertRaises(ProviderError) as ctx:
                provider.generate_text("Prompt")
            self.assertEqual(ctx.exception.provider, "gemini")
            self.assertFalse(ctx.exception.retryable)

    @patch("src.providers.gemini.genai.Client")
    def test_429_and_503_errors_are_retryable(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        provider = GeminiProvider(api_key="secret-key-123", model="gemini-3.5-flash-lite")

        for code in (429, 503):
            mock_client.models.generate_content.side_effect = errors.APIError(
                code, {"message": "Temporary error"}
            )
            with self.assertRaises(ProviderError) as ctx:
                provider.generate_text("Prompt")
            self.assertEqual(ctx.exception.provider, "gemini")
            self.assertEqual(ctx.exception.status_code, code)
            self.assertTrue(ctx.exception.retryable)

    @patch("src.providers.gemini.genai.Client")
    def test_other_api_errors_are_not_retryable(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        provider = GeminiProvider(api_key="secret-key-123", model="gemini-3.5-flash-lite")

        mock_client.models.generate_content.side_effect = errors.APIError(
            400, {"message": "Bad request"}
        )
        with self.assertRaises(ProviderError) as ctx:
            provider.generate_text("Prompt")
        self.assertEqual(ctx.exception.provider, "gemini")
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertFalse(ctx.exception.retryable)

    @patch("src.providers.gemini.genai.Client")
    def test_api_key_never_appears_in_error_messages(self, mock_client_cls):
        mock_client = mock_client_cls.return_value
        secret = "AIzaSySecretTestKey999"
        provider = GeminiProvider(api_key=secret, model="gemini-3.5-flash-lite")

        mock_client.models.generate_content.side_effect = errors.APIError(
            403, {"message": f"Invalid key {secret}"}
        )
        with self.assertRaises(ProviderError) as ctx:
            provider.generate_text("Prompt")
        self.assertNotIn(secret, str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
