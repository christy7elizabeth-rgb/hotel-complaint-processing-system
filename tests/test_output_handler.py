import json
from pathlib import Path
from src.output_handler import save_complaint_outputs

test_data = {
    "name": "John Mathew",
    "email": "john@example.com",
    "category": "Maintenance",
    "escalation": True,
    "status": "Open"
}

save_complaint_outputs(
    filename="test_complaint.txt",
    complaint_data=test_data,
    customer_reply="This is a test customer reply.",
    case_summary="This is a test internal summary."
)

# Verify all three files exist
output_files = [
    Path("output/test_complaint_txt.json"),
    Path("output/test_complaint_txt_reply.txt"),
    Path("output/test_complaint_txt_summary.txt")
]

for file_path in output_files:
    assert file_path.exists(), f"Missing file: {file_path}"
    print(f"PASS: {file_path} exists")

# Verify JSON content
with open(output_files[0], encoding="utf-8") as file:
    saved_data = json.load(file)

assert saved_data == test_data
print("PASS: JSON content is correct")

# Verify text content
assert output_files[1].read_text(encoding="utf-8") == "This is a test customer reply."
assert output_files[2].read_text(encoding="utf-8") == "This is a test internal summary."
print("PASS: Text contents are correct")

# Regression test: same stem with different extensions (.pdf and .docx)
pdf_data = {**test_data, "name": "PDF Guest"}
docx_data = {**test_data, "name": "DOCX Guest"}

save_complaint_outputs(
    filename="complaint.pdf",
    complaint_data=pdf_data,
    customer_reply="PDF reply",
    case_summary="PDF summary",
)
save_complaint_outputs(
    filename="complaint.docx",
    complaint_data=docx_data,
    customer_reply="DOCX reply",
    case_summary="DOCX summary",
)

assert json.loads(Path("output/complaint_pdf.json").read_text(encoding="utf-8")) == pdf_data
assert Path("output/complaint_pdf_reply.txt").read_text(encoding="utf-8") == "PDF reply"
assert Path("output/complaint_pdf_summary.txt").read_text(encoding="utf-8") == "PDF summary"

assert json.loads(Path("output/complaint_docx.json").read_text(encoding="utf-8")) == docx_data
assert Path("output/complaint_docx_reply.txt").read_text(encoding="utf-8") == "DOCX reply"
assert Path("output/complaint_docx_summary.txt").read_text(encoding="utf-8") == "DOCX summary"
print("PASS: Same-stem collision regression test passed")
