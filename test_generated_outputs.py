import json
from pathlib import Path
from src.schemas import ComplaintData

OUTPUT_DIR = Path("output")

expected_escalation = {
    "complaint_001": True,
    "complaint_002": False,
    "complaint_003": False,
    "complaint_004": False,
    "complaint_005": True,
    "complaint_006": False,
}

for file_id, expected in expected_escalation.items():
    json_path = OUTPUT_DIR / f"{file_id}.json"
    reply_path = OUTPUT_DIR / f"{file_id}_reply.txt"
    summary_path = OUTPUT_DIR / f"{file_id}_summary.txt"

    assert json_path.exists(), f"Missing JSON: {file_id}"
    assert reply_path.exists(), f"Missing reply: {file_id}"
    assert summary_path.exists(), f"Missing summary: {file_id}"

    data = json.loads(json_path.read_text(encoding="utf-8"))
    complaint = ComplaintData.model_validate(data)

    assert complaint.escalation == expected, (
        f"{file_id}: expected escalation={expected}, "
        f"got {complaint.escalation}"
    )

    assert reply_path.read_text(encoding="utf-8").strip()
    assert summary_path.read_text(encoding="utf-8").strip()

print("All 6 generated outputs validated successfully.")
