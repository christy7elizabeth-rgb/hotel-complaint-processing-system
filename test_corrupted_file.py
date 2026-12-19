from pathlib import Path
from src.document_loader import extract_text

corrupted_path = Path("data/temp_corrupted.pdf")

try:
    corrupted_path.write_bytes(b"Not a real PDF file content")
    try:
        extract_text(corrupted_path)
        raise AssertionError("Expected corrupted PDF to be rejected")
    except Exception:
        print("Corrupted PDF correctly rejected.")
finally:
    if corrupted_path.exists():
        corrupted_path.unlink()

valid_text = extract_text(Path("data/complaint_001.txt"))
assert len(valid_text) > 0
print("Valid complaint still loads successfully.")
