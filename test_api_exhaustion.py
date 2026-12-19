from unittest.mock import patch, MagicMock
from src.providers import ProviderError
from src.ai_processor import generate_ai_response


def test_api_exhaustion():
    error = ProviderError(
        "Rate limit exceeded",
        provider="gemini",
        status_code=429,
        retryable=True,
    )
    mock_provider = MagicMock()
    mock_provider.generate_text.side_effect = error

    with (
        patch("src.ai_processor.time.sleep"),
        patch("src.ai_processor.get_provider", return_value=mock_provider),
    ):
        try:
            generate_ai_response("Test prompt")
            raise AssertionError("Expected ProviderError was not raised")
        except ProviderError as caught:
            assert caught.status_code == 429
            assert mock_provider.generate_text.call_count == 3

    print("API exhaustion test passed.")
    print("Temporary error retried 3 times.")
    print("Final error correctly raised.")


if __name__ == "__main__":
    test_api_exhaustion()
