from unittest.mock import patch, MagicMock
from src.ai_processor import generate_ai_response

mock_provider = MagicMock()
mock_provider.generate_text.return_value = "Mock response"

with patch("src.ai_processor.time.sleep") as mock_sleep:
    with patch(
        "src.ai_processor.get_provider",
        return_value=mock_provider,
    ):
        result = generate_ai_response("Test prompt")

        assert result.text == "Mock response"
        mock_sleep.assert_called_once_with(4.2)
        mock_provider.generate_text.assert_called_once_with("Test prompt")

print("Rate limiter test passed.")
