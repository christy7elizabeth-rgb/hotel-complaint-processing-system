from pathlib import Path
from src.document_loader import extract_text

for file_path in sorted(Path("data").iterdir()):
    if file_path.suffix.lower() not in {".txt", ".pdf", ".docx"}:
        continue
    print(f"\n{'=' * 60}")
    print(f"SOURCE: {file_path.name}")
    print("=" * 60)
    print(extract_text(file_path))
