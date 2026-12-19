from unittest.mock import patch
from google.genai import errors
from src.ai_processor import generate_ai_response

# Test 1: Temporary 429 error, followed by success
with patch("src.ai_processor.time.sleep"):
    with patch(
        "src.ai_processor.client.models.generate_content"
    ) as mock_generate:
        mock_generate.side_effect = [
            errors.APIError(429, {"message": "Rate limit"}),
            "Mock response",
        ]

        result = generate_ai_response("Test prompt")

        assert result == "Mock response"
        assert mock_generate.call_count == 2

print("429 retry test passed.")

# Test 2: Permanent 400 error, no retry
with patch("src.ai_processor.time.sleep"):
    with patch(
        "src.ai_processor.client.models.generate_content"
    ) as mock_generate:
        mock_generate.side_effect = errors.APIError(
            400, {"message": "Invalid request"}
        )

        try:
            generate_ai_response("Test prompt")
            raise AssertionError("Expected APIError was not raised")
        except errors.APIError as error:
            assert error.code == 400
            assert mock_generate.call_count == 1

print("Permanent error test passed.")
