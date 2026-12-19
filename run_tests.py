import subprocess
import sys

TESTS = [
    "test_loader.py",
    "test_business_rules.py",
    "test_escalation_integration.py",
    "test_output_handler.py",
    "test_rate_limiter.py",
    "test_api_retries.py",
    "test_empty_response.py",
    "test_generated_outputs.py",
    "test_final_report.py",
    "test_corrupted_file.py",
    "test_batch_failure.py",
    "test_api_exhaustion.py",
    "test_api_batch_failure.py",
    "test_output_failure.py",
    "test_report_failure.py",
]


def main():
    passed = 0
    failed = 0

    for test_file in TESTS:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=True,
            text=True,
        )
        if result.returncode == 0:
            print(f"PASS | {test_file}")
            passed += 1
        else:
            print(f"FAIL | {test_file} (exit code {result.returncode})")
            if result.stderr.strip():
                print(result.stderr.strip())
            failed += 1

    print(f"\nSummary: {passed} passed, {failed} failed (total {len(TESTS)})")

    if failed > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
