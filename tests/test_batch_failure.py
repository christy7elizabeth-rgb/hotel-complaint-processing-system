from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from src.schemas import ComplaintData
import main


def test_batch_continues():
    with TemporaryDirectory() as temp_dir:
        data_dir = Path(temp_dir)

        # Create one corrupted PDF and one valid TXT.
        (data_dir / "01_corrupted.pdf").write_text(
            "This is not a valid PDF.",
            encoding="utf-8"
        )
        (data_dir / "02_valid.txt").write_text(
            "Test complaint",
            encoding="utf-8"
        )

        # Fake AI output for the valid complaint.
        complaint = ComplaintData(
            name="Test Guest",
            email="test@example.com",
            category="Maintenance",
            escalation=False,
            status="Open"
        )

        saved_results = []

        with (
            patch.object(main, "DATA_DIR", data_dir),
            patch.object(main, "extract_complaint_data", return_value=complaint),
            patch.object(main, "generate_customer_reply", return_value="Mock reply"),
            patch.object(main, "generate_case_summary", return_value="Mock summary"),
            patch.object(main, "save_complaint_outputs"),
            patch.object(main, "save_final_report", side_effect=saved_results.extend),
        ):
            main.main()

        assert len(saved_results) == 2
        results_by_file = {r["filename"]: r for r in saved_results}
        assert results_by_file["01_corrupted.pdf"]["processing_status"] == "Failed"
        assert results_by_file["02_valid.txt"]["processing_status"] == "Success"

        print("Batch failure test passed.")
        print("Corrupted document: Failed as expected.")
        print("Valid document: Processed successfully.")
        print("Batch continued after failure.")


if __name__ == "__main__":
    test_batch_continues()
