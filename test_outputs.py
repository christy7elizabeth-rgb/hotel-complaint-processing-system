from pathlib import Path
from src.document_loader import extract_text
from src.ai_processor import (
    extract_complaint_data,
    generate_customer_reply,
    generate_case_summary,
)

file_path = Path("data/complaint_001.txt")

complaint_text = extract_text(file_path)

complaint = extract_complaint_data(complaint_text)

customer_reply = generate_customer_reply(
    complaint_text, complaint
)

case_summary = generate_case_summary(
    complaint_text, complaint
)

print("\n--- EXTRACTED DATA ---")
print(complaint.model_dump())

print("\n--- CUSTOMER REPLY ---")
print(customer_reply)

print("\n--- INTERNAL CASE SUMMARY ---")
print(case_summary)
