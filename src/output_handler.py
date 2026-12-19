import json
from pathlib import Path

OUTPUT_DIR = Path("output")


def save_complaint_outputs(
    filename: str,
    complaint_data: dict,
    customer_reply: str,
    case_summary: str
):
    OUTPUT_DIR.mkdir(exist_ok=True)

    path = Path(filename)
    ext = path.suffix.lstrip(".").lower()
    file_id = f"{path.stem}_{ext}" if ext else path.stem

    json_path = OUTPUT_DIR / f"{file_id}.json"
    reply_path = OUTPUT_DIR / f"{file_id}_reply.txt"
    summary_path = OUTPUT_DIR / f"{file_id}_summary.txt"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(complaint_data, file, indent=4)

    reply_path.write_text(customer_reply, encoding="utf-8")
    summary_path.write_text(case_summary, encoding="utf-8")
