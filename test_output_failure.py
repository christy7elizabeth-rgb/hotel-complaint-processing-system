from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from src.schemas import ComplaintData
import main


def test_output_failure():
    with TemporaryDirectory() as temp_dir:
        data_dir = Path(temp_dir)

        for filename in ["01_output_failure.txt", "02_valid.txt"]:
            (data_dir / filename).write_text("Test complaint")

        complaint = ComplaintData(
            name="Test Guest",
            email="test@example.com",
            category="Maintenance",
            escalation=False,
            status="Open"
        )

        saved_results = []

        def fake_save(filename, **kwargs):
            if filename == "01_output_failure.txt":
                raise OSError("Simulated disk write failure")

        with (
            patch.object(main, "DATA_DIR", data_dir),
            patch.object(
                main, "extract_complaint_data",
                return_value=complaint
            ),
            patch.object(
                main, "generate_customer_reply",
                return_value="Test reply"
            ),
            patch.object(
                main, "generate_case_summary",
                return_value="Test summary"
            ),
            patch.object(
                main, "save_complaint_outputs",
                side_effect=fake_save
            ),
            patch.object(
                main, "save_final_report",
                side_effect=lambda results: saved_results.extend(results)
            )
        ):
            main.main()

        assert saved_results[0]["processing_status"] == "Failed"
        assert saved_results[1]["processing_status"] == "Success"

        print("\nOutput failure test passed.")
        print("First complaint: Failed to save.")
        print("Second complaint: Processed successfully.")
        print("Batch continued after output failure.")


if __name__ == "__main__":
    test_output_failure()
