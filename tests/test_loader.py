from pathlib import Path
from src.document_loader import extract_text

DATA_DIR = Path("data")

for file_path in DATA_DIR.iterdir():
    if file_path.is_file():
        try:
            text = extract_text(file_path)
            print(f"\n{'=' * 50}")
            print(f"FILE: {file_path.name}")
            print(f"EXTRACTED CHARACTERS: {len(text)}")
            print(text[:200])
        except Exception as error:
            print(f"FAILED: {file_path.name} - {error}")
