from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from src.schemas import ComplaintData
import main


def test_report_failure():
    with TemporaryDirectory() as temp_dir:
        data_dir = Path(temp_dir)
        (data_dir / "01_valid.txt").write_text("Test complaint", encoding="utf-8")

        complaint = ComplaintData(
            name="Test Guest",
            email="test@example.com",
            category="Maintenance",
            escalation=False,
            status="Open",
        )

        with (
            patch.object(main, "DATA_DIR", data_dir),
            patch.object(main, "extract_complaint_data", return_value=complaint),
            patch.object(main, "generate_customer_reply", return_value="Test reply"),
            patch.object(main, "generate_case_summary", return_value="Test summary"),
            patch.object(main, "save_complaint_outputs"),
            patch.object(
                main,
                "save_final_report",
                side_effect=OSError("Simulated CSV write failure"),
            ),
        ):
            main.main()

        print("Report failure test passed.")


if __name__ == "__main__":
    test_report_failure()
