from types import SimpleNamespace
from unittest.mock import patch
from src.schemas import ComplaintData
from src.ai_processor import (
    extract_complaint_data,
    generate_customer_reply,
    generate_case_summary,
)

sample_complaint = ComplaintData(
    name="John Mathew",
    email="john@example.com",
    category="Maintenance",
    escalation=True,
    status="Open",
)

with patch(
    "src.ai_processor.generate_ai_response"
) as mock_generate:
    mock_generate.return_value = SimpleNamespace(text="")

    # 1. Extraction
    try:
        extract_complaint_data("Test complaint")
        raise AssertionError("Expected ValueError was not raised")
    except ValueError as error:
        assert "empty response" in str(error).lower()
        print("Extraction: empty response handled correctly.")

    # 2. Customer reply
    try:
        generate_customer_reply("Test complaint", sample_complaint)
        raise AssertionError("Expected ValueError was not raised")
    except ValueError as error:
        assert "empty response" in str(error).lower()
        print("Customer reply: empty response handled correctly.")

    # 3. Case summary
    try:
        generate_case_summary("Test complaint", sample_complaint)
        raise AssertionError("Expected ValueError was not raised")
    except ValueError as error:
        assert "empty response" in str(error).lower()
        print("Case summary: empty response handled correctly.")

print("All empty response tests passed.")
