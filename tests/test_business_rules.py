from pathlib import Path
from src.document_loader import extract_text
from src.business_rules import determine_escalation

DATA_DIR = Path("data")

expected_results = {
    "complaint_001.txt": True,
    "complaint_002.pdf": False,
    "complaint_003.docx": False,
    "complaint_004.txt": False,
    "complaint_005.pdf": True,
    "complaint_006.docx": False,
}

for filename, expected in expected_results.items():
    file_path = DATA_DIR / filename
    complaint_text = extract_text(file_path)
    actual = determine_escalation(complaint_text)
    result = "PASS" if actual == expected else "FAIL"
    print(
        f"{result} | {filename} | "
        f"Expected: {expected} | Actual: {actual}"
    )
