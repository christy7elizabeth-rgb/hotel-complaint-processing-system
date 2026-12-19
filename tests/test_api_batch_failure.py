from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from google.genai import errors
from src.schemas import ComplaintData
import main


def test_api_batch_failure():
    with TemporaryDirectory() as temp_dir:
        data_dir = Path(temp_dir)

        (data_dir / "01_api_failure.txt").write_text(
            "First complaint"
        )
        (data_dir / "02_valid.txt").write_text(
            "Second complaint"
        )

        api_error = errors.APIError(
            429,
            {"message": "Rate limit exceeded"}
        )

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
            patch.object(
                main,
                "extract_complaint_data",
                side_effect=[api_error, complaint]
            ),
            patch.object(
                main, "generate_customer_reply",
                return_value="Test reply"
            ),
            patch.object(
                main, "generate_case_summary",
                return_value="Test summary"
            ),
            patch.object(main, "save_complaint_outputs"),
            patch.object(
                main, "save_final_report",
                side_effect=lambda results: saved_results.extend(results)
            )
        ):
            main.main()

        assert saved_results[0]["processing_status"] == "Failed"
        assert saved_results[1]["processing_status"] == "Success"

        print("\nAPI batch failure test passed.")
        print("First complaint: Failed.")
        print("Second complaint: Successful.")


if __name__ == "__main__":
    test_api_batch_failure()
