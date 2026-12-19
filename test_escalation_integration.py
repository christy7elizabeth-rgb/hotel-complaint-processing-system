from unittest.mock import patch, MagicMock
from pathlib import Path
from src.document_loader import extract_text
from src.ai_processor import extract_complaint_data

# Test 1: Provider says True, but rules say False
text = extract_text(Path("data/complaint_002.pdf"))
mock_provider = MagicMock()
mock_provider.generate_text.return_value = '''{
    "name": "Sarah Wilson",
    "email": "sarah.wilson@example.com",
    "category": "Housekeeping",
    "escalation": true,
    "status": "Open"
}'''

with patch("src.ai_processor.get_provider", return_value=mock_provider):
    result = extract_complaint_data(text)
    assert result.escalation is False
    print("PASS: Python overrode provider's incorrect True")

# Test 2: Provider says False, but rules say True
text = extract_text(Path("data/complaint_005.pdf"))
mock_provider.generate_text.return_value = '''{
    "name": "David Thomas",
    "email": "david.thomas@example.com",
    "category": "Maintenance",
    "escalation": false,
    "status": "Open"
}'''

with patch("src.ai_processor.get_provider", return_value=mock_provider):
    result = extract_complaint_data(text)
    assert result.escalation is True
    print("PASS: Python overrode provider's incorrect False")
