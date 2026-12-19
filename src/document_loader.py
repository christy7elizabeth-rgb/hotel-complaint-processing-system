from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_text(file_path: Path) -> str:
    extension = file_path.suffix.lower()

    if extension == ".txt":
        text = file_path.read_text(encoding="utf-8")
    elif extension == ".pdf":
        reader = PdfReader(file_path)
        text = "\n".join(
            page.extract_text() or "" for page in reader.pages
        )
    elif extension == ".docx":
        document = Document(file_path)
        text = "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )
    else:
        raise ValueError(f"Unsupported file format: {extension}")

    if not text.strip():
        raise ValueError(f"No readable text found in {file_path.name}")

    return text.strip()
