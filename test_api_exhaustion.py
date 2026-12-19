from unittest.mock import patch
from google.genai import errors
from src.ai_processor import generate_ai_response


def test_api_exhaustion():
    error = errors.APIError(
        429,
        {"message": "Rate limit exceeded"}
    )

    with (
        patch("src.ai_processor.time.sleep"),
        patch(
            "src.ai_processor.client.models.generate_content",
            side_effect=error
        ) as mock_api
    ):
        try:
            generate_ai_response("Test prompt")
            raise AssertionError("Expected API error was not raised")
        except errors.APIError as caught:
            assert caught.code == 429
            assert mock_api.call_count == 3

    print("API exhaustion test passed.")
    print("Temporary error retried 3 times.")
    print("Final error correctly raised.")


if __name__ == "__main__":
    test_api_exhaustion()
