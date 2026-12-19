# Hotel Complaint Processing System

An automated Python pipeline that reads hotel guest complaints (`.txt`, `.pdf`, `.docx`), extracts structured data using a configurable AI provider (Gemini, OpenAI, Anthropic, Grok, or DeepSeek), applies deterministic Python business rules for escalation, validates outputs with Pydantic, and generates draft customer replies, internal management summaries, and a consolidated CSV report.

> **Note:** This system generates a **draft** customer reply and an internal case summary for review. It does **not** send emails or resolve complaints automatically.

## Architecture

```mermaid
flowchart TD
    A["Complaint Documents<br/>TXT / PDF / DOCX"] --> B["Text Extraction<br/>document_loader.py"]
    B --> C["AI Data Extraction<br/>Selected AIProvider"]
    C --> D["Business Rules<br/>Override escalation"]
    D --> E["Pydantic Validation<br/>ComplaintData"]
    E --> F["AI Customer Reply<br/>Selected AIProvider"]
    E --> G["AI Internal Summary<br/>Selected AIProvider"]
    F --> H["Output Handler<br/>JSON + Reply TXT + Summary TXT"]
    G --> H
    H --> I["Processing Results"]
    I --> J["Final CSV Report<br/>pandas"]
    B -.-> K["Logging<br/>logs/processing.log"]
    C -.-> K
    I -.-> K
```

## Project Structure

```
hotel_complaint_system/
├── data/                   # Incoming complaint documents (.txt, .pdf, .docx)
├── logs/                   # Processing logs (processing.log)
├── output/                 # Generated JSON, reply TXT, summary TXT, and final_report.csv
├── sample_output/          # Tracked sample outputs for reviewers
├── src/
│   ├── providers/          # base.py, gemini.py, openai_provider.py, anthropic_provider.py, grok_provider.py, deepseek_provider.py
│   ├── ai_processor.py     # Provider selection, rate limiting, retries, and prompts
│   ├── business_rules.py   # Deterministic escalation rules (determine_escalation)
│   ├── document_loader.py  # Text extraction for TXT, PDF, and DOCX
│   ├── output_handler.py   # Saves per-complaint JSON and TXT outputs
│   └── schemas.py          # Pydantic schema (ComplaintData)
├── tests/                  # All 21 offline test files (50 tests total)
├── main.py                 # Main orchestration pipeline and CSV report generation
├── run_tests.py            # Consolidated offline test runner
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
└── .gitignore
```

## Setup

1. **Create and activate a virtual environment:**

   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**

   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure your AI provider and API key:**

   Copy `.env.example` to `.env` and set `AI_PROVIDER`, `AI_API_KEY`, and `AI_MODEL`:

   ```env
   AI_PROVIDER=gemini
   AI_API_KEY=your_api_key
   AI_MODEL=gemini-3.5-flash-lite
   ```

   Supported `AI_PROVIDER` values:
   - `gemini` (Google Gemini — defaults to `gemini-3.5-flash-lite`; also supports `GEMINI_API_KEY` as a fallback)
   - `openai` (OpenAI — e.g. `gpt-4o-mini`)
   - `anthropic` (Anthropic Claude — e.g. `claude-3-5-sonnet-latest`)
   - `grok` (xAI Grok — e.g. `grok-3-mini`)
   - `deepseek` (DeepSeek — e.g. `deepseek-chat`)

## Usage

Place complaint files (`.txt`, `.pdf`, `.docx`) in the `data/` folder and run:

```powershell
python main.py
```

For each complaint, the system saves three files in `output/` (including the source extension, e.g., `complaint_001_txt.json`, `complaint_002_pdf.json`, `complaint_003_docx.json`):
- `<stem>_<ext>.json` — Validated complaint metadata (`name`, `email`, `category`, `escalation`, `status`)
- `<stem>_<ext>_reply.txt` — Draft customer email reply
- `<stem>_<ext>_summary.txt` — Internal management case summary

After processing all documents, it generates `output/final_report.csv` with one row per complaint (including any failed documents) and writes a timestamped log to `logs/processing.log`.

## Prerequisites

- **Python 3.12+**
- **pip**
- **An API key** for your chosen AI provider (`gemini`, `openai`, `anthropic`, `grok`, or `deepseek`)

## Testing

Run all 21 offline test files (50 tests total) with a single command (no API calls or quota consumed):

```powershell
python run_tests.py
```

## Sample Input & Output

**Sample Input (`data/complaint_001.txt`):**

```text
Subject: Air Conditioning Not Working – Room 204
My name is John Mathew, and I am staying in room 204.
The air conditioning in my room has not been working since yesterday evening. I contacted the reception twice, but the issue has still not been resolved.
Email: john@example.com
```

**Generated JSON (`sample_output/complaint_001_txt.json`):**

```json
{
    "name": "John Mathew",
    "email": "john@example.com",
    "category": "Maintenance",
    "escalation": true,
    "status": "Open"
}
```

**Generated CSV Row (`sample_output/final_report.csv`):**

```csv
filename,name,email,category,escalation,status,processing_status,error
complaint_001.txt,John Mathew,john@example.com,Maintenance,True,Open,Success,
```

## Error Handling & Retry Behaviour

- **Conservative Delay:** Waits 4.2 seconds before each AI API attempt across all selected providers to reduce the risk of hitting rate limits.
- **Controlled Retries:** Temporary HTTP `429` (rate limit) and `503` (service unavailable) errors are retried up to a maximum of 3 attempts, with exponential backoff waits of 5 seconds and 10 seconds. Other API errors fail immediately without retrying.
- **Per-File Isolation:** Failures in document loading, AI processing, or saving outputs are caught per complaint, logged to `logs/processing.log`, and recorded in `output/final_report.csv` without stopping the remaining batch.
- **Report Protection:** Failures when writing `output/final_report.csv` are caught and logged without crashing the application.

## Known Limitations

- **Keyword-Based Escalation:** `determine_escalation()` uses keyword matching, which may miss differently worded urgent complaints.
- **API Quota Limits:** Provider API quotas can still be exhausted during large batches; the 4.2-second delay is a conservative buffer, not a formal rate-limiting algorithm.
- **AI Output Variability:** Generated replies and summaries can vary slightly across runs despite strict prompt rules.
- **No Automatic Email Sending:** Customer replies are saved as drafts only and are not sent automatically.

## Security

- **Never commit `.env`, API keys, or credentials** to version control.
- `.env` is listed in `.gitignore`. Use `.env.example` as a template for sharing required environment variable names.
