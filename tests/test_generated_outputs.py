import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch, MagicMock
from src.document_loader import extract_text
from src.ai_processor import (
    extract_complaint_data,
    generate_customer_reply,
    generate_case_summary,
)
from src.schemas import ComplaintData
import src.output_handler as output_handler

DATA_DIR = Path("data")

expected_escalation = {
    "complaint_001.txt": ("complaint_001_txt", True),
    "complaint_002.pdf": ("complaint_002_pdf", False),
    "complaint_003.docx": ("complaint_003_docx", False),
    "complaint_004.txt": ("complaint_004_txt", False),
    "complaint_005.pdf": ("complaint_005_pdf", True),
    "complaint_006.docx": ("complaint_006_docx", False),
}

mock_json = json.dumps({
    "name": "Test Guest",
    "email": "guest@example.com",
    "category": "Maintenance",
    "escalation": False,
    "status": "Open",
})

mock_provider = MagicMock()

with TemporaryDirectory() as temp_dir:
    temp_output = Path(temp_dir)

    with (
        patch.object(output_handler, "OUTPUT_DIR", temp_output),
        patch("src.ai_processor.get_provider", return_value=mock_provider),
        patch("src.ai_processor.time.sleep"),
    ):
        for src_name, (file_id, expected) in expected_escalation.items():
            expected_reply = f"Draft reply for {src_name}"
            expected_summary = f"Internal summary for {src_name}"
            mock_provider.generate_text.side_effect = [
                mock_json,
                expected_reply,
                expected_summary,
            ]

            complaint_text = extract_text(DATA_DIR / src_name)
            complaint = extract_complaint_data(complaint_text)
            customer_reply = generate_customer_reply(complaint_text, complaint)
            case_summary = generate_case_summary(complaint_text, complaint)

            output_handler.save_complaint_outputs(
                filename=src_name,
                complaint_data=complaint.model_dump(mode="json"),
                customer_reply=customer_reply,
                case_summary=case_summary,
            )

            json_path = temp_output / f"{file_id}.json"
            reply_path = temp_output / f"{file_id}_reply.txt"
            summary_path = temp_output / f"{file_id}_summary.txt"

            assert json_path.exists(), f"Missing JSON: {file_id}"
            assert reply_path.exists(), f"Missing reply: {file_id}"
            assert summary_path.exists(), f"Missing summary: {file_id}"

            data = json.loads(json_path.read_text(encoding="utf-8"))
            validated = ComplaintData.model_validate(data)
            assert validated.escalation == expected, (
                f"{file_id}: expected escalation={expected}, "
                f"got {validated.escalation}"
            )
            assert reply_path.read_text(encoding="utf-8") == expected_reply
            assert summary_path.read_text(encoding="utf-8") == expected_summary

print("All 6 generated outputs validated successfully.")
