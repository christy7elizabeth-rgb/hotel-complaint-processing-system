from pathlib import Path
from src.document_loader import extract_text
from src.ai_processor import extract_complaint_data

file_path = Path("data/complaint_001.txt")

complaint_text = extract_text(file_path)

result = extract_complaint_data(complaint_text)

print("GEMINI RESPONSE:")
print(result.model_dump())
print(type(result))
