import pandas as pd
from pathlib import Path
from main import save_final_report

test_results = [
    {
        "filename": "complaint_001.txt",
        "name": "John Mathew",
        "email": "john@example.com",
        "category": "Maintenance",
        "escalation": True,
        "status": "Open",
        "processing_status": "Success",
        "error": "",
    },
    {
        "filename": "complaint_002.pdf",
        "name": "",
        "email": "",
        "category": "",
        "escalation": "",
        "status": "",
        "processing_status": "Failed",
        "error": "Test error",
    },
]

save_final_report(test_results)

report = pd.read_csv("output/final_report.csv")

assert len(report) == 2
assert report.iloc[0]["name"] == "John Mathew"
assert report.iloc[0]["processing_status"] == "Success"
assert report.iloc[1]["processing_status"] == "Failed"
assert report.iloc[1]["error"] == "Test error"

print("CSV generation test passed.")
print(report)
