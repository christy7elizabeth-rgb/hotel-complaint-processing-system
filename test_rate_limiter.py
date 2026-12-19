from unittest.mock import patch
from src.ai_processor import generate_ai_response

with patch("src.ai_processor.time.sleep") as mock_sleep:
    with patch(
        "src.ai_processor.client.models.generate_content"
    ) as mock_generate:
        mock_generate.return_value = "Mock response"

        result = generate_ai_response("Test prompt")

        assert result == "Mock response"
        mock_sleep.assert_called_once_with(4.2)
        mock_generate.assert_called_once()

print("Rate limiter test passed.")
