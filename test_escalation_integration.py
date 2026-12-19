from types import SimpleNamespace
from unittest.mock import patch
from pathlib import Path
from src.document_loader import extract_text
from src.ai_processor import extract_complaint_data

# Test 1: Gemini says True, but rules say False
text = extract_text(Path("data/complaint_002.pdf"))
fake_response = SimpleNamespace(
    text='''{
        "name": "Sarah Wilson",
        "email": "sarah.wilson@example.com",
        "category": "Housekeeping",
        "escalation": true,
        "status": "Open"
    }'''
)
with patch(
    "src.ai_processor.client.models.generate_content",
    return_value=fake_response
):
    result = extract_complaint_data(text)
    assert result.escalation is False
    print("PASS: Python overrode Gemini's incorrect True")

# Test 2: Gemini says False, but rules say True
text = extract_text(Path("data/complaint_005.pdf"))
fake_response = SimpleNamespace(
    text='''{
        "name": "David Thomas",
        "email": "david.thomas@example.com",
        "category": "Maintenance",
        "escalation": false,
        "status": "Open"
    }'''
)
with patch(
    "src.ai_processor.client.models.generate_content",
    return_value=fake_response
):
    result = extract_complaint_data(text)
    assert result.escalation is True
    print("PASS: Python overrode Gemini's incorrect False")
