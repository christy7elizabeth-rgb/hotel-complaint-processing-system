import os
import subprocess
import sys

TESTS = [
    "tests/test_loader.py",
    "tests/test_business_rules.py",
    "tests/test_escalation_integration.py",
    "tests/test_output_handler.py",
    "tests/test_rate_limiter.py",
    "tests/test_api_retries.py",
    "tests/test_empty_response.py",
    "tests/test_generated_outputs.py",
    "tests/test_final_report.py",
    "tests/test_corrupted_file.py",
    "tests/test_batch_failure.py",
    "tests/test_api_exhaustion.py",
    "tests/test_api_batch_failure.py",
    "tests/test_output_failure.py",
    "tests/test_report_failure.py",
    "tests/test_provider_base.py",
    "tests/test_gemini_provider.py",
    "tests/test_openai_provider.py",
    "tests/test_anthropic_provider.py",
    "tests/test_grok_provider.py",
    "tests/test_deepseek_provider.py",
]


def main():
    passed = 0
    failed = 0
    repo_root = os.path.dirname(os.path.abspath(__file__))
    env = os.environ.copy()
    env["PYTHONPATH"] = repo_root

    for test_file in TESTS:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=True,
            text=True,
            env=env,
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
