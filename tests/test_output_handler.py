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
    Path("output/test_complaint.json"),
    Path("output/test_complaint_reply.txt"),
    Path("output/test_complaint_summary.txt")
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
