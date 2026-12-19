import logging
import pandas as pd
from pathlib import Path
from src.document_loader import extract_text
from src.ai_processor import (
    extract_complaint_data,
    generate_customer_reply,
    generate_case_summary,
)
from src.output_handler import save_complaint_outputs

DATA_DIR = Path("data")
SUPPORTED_FORMATS = {".txt", ".pdf", ".docx"}
LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "processing.log"


def setup_logging():
    LOG_DIR.mkdir(exist_ok=True)
    logging.basicConfig(
        filename=LOG_FILE,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8",
        force=True,
    )


def save_final_report(results):
    report_path = Path("output") / "final_report.csv"
    df = pd.DataFrame(results)
    df.to_csv(
        report_path,
        index=False,
        encoding="utf-8-sig"
    )
    logging.info("Final report saved: %s", report_path)


def process_complaint(file_path: Path):
    print(f"\nProcessing: {file_path.name}")

    # Step 1: Extract document text
    complaint_text = extract_text(file_path)

    # Step 2: Extract and validate complaint information
    complaint = extract_complaint_data(complaint_text)

    # Step 3: Generate customer reply
    customer_reply = generate_customer_reply(
        complaint_text, complaint
    )

    # Step 4: Generate internal summary
    case_summary = generate_case_summary(
        complaint_text, complaint
    )

    # Step 5: Save all generated outputs
    save_complaint_outputs(
        filename=file_path.name,
        complaint_data=complaint.model_dump(mode="json"),
        customer_reply=customer_reply,
        case_summary=case_summary,
    )

    print(f"Successfully processed: {file_path.name}")
    return complaint


def main():
    setup_logging()

    files = [
        file for file in DATA_DIR.iterdir()
        if file.is_file()
        and file.suffix.lower() in SUPPORTED_FORMATS
    ]

    if not files:
        print("No complaint documents found.")
        return

    print(f"Found {len(files)} complaint documents.")
    logging.info("Found %s complaint documents.", len(files))

    results = []

    for file_path in files:
        try:
            logging.info("Processing: %s", file_path.name)
            complaint = process_complaint(file_path)
            results.append({
                "filename": file_path.name,
                "name": complaint.name,
                "email": complaint.email,
                "category": complaint.category,
                "escalation": complaint.escalation,
                "status": complaint.status,
                "processing_status": "Success",
                "error": "",
            })
            logging.info("Successfully processed: %s", file_path.name)
        except Exception as error:
            logging.exception("Failed to process: %s", file_path.name)
            results.append({
                "filename": file_path.name,
                "name": "",
                "email": "",
                "category": "",
                "escalation": "",
                "status": "",
                "processing_status": "Failed",
                "error": str(error),
            })
            print(f"FAILED: {file_path.name} - {error}")

    try:
        save_final_report(results)
        print("\nProcessing completed.")
    except Exception as error:
        logging.exception("Failed to generate final report.")
        print(f"\nProcessing completed, but final report failed: {error}")


if __name__ == "__main__":
    main()
