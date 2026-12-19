from unittest.mock import patch, MagicMock
from src.providers import ProviderError
from src.ai_processor import generate_ai_response

# Test 1: Temporary retryable error (429), followed by success
mock_provider = MagicMock()
mock_provider.generate_text.side_effect = [
    ProviderError("Rate limit", provider="gemini", status_code=429, retryable=True),
    "Mock response",
]

with patch("src.ai_processor.time.sleep"):
    with patch("src.ai_processor.get_provider", return_value=mock_provider) as mock_get_provider:
        result = generate_ai_response("Test prompt")

        assert result.text == "Mock response"
        assert mock_provider.generate_text.call_count == 2
        mock_get_provider.assert_called_once()

print("429 retry test passed.")

# Test 2: Permanent non-retryable error (400), no retry
mock_provider_perm = MagicMock()
mock_provider_perm.generate_text.side_effect = ProviderError(
    "Invalid request", provider="gemini", status_code=400, retryable=False
)

with patch("src.ai_processor.time.sleep"):
    with patch("src.ai_processor.get_provider", return_value=mock_provider_perm):
        try:
            generate_ai_response("Test prompt")
            raise AssertionError("Expected ProviderError was not raised")
        except ProviderError as error:
            assert error.status_code == 400
            assert mock_provider_perm.generate_text.call_count == 1

print("Permanent error test passed.")
