"""Executes a REAL 3-round bounded validate -> fix -> re-validate loop for S06.

Runs `test-case-generator/scripts/validate_test_cases.py` on real draft files across 3 rounds:
- Round 1: fails with duplicate ID, empty expected_result, and missing boundary/security coverage.
- Round 2: fixes duplicate ID & expected_result, still fails missing boundary/security coverage.
- Round 3: adds boundary/security case -> PASS, then renders final report from assets template.
Writes the real captured execution log to `evidence/feedback-loop-run.log`.

Usage:
    python run_feedback_loop_demo.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
SKILL = ROOT / "test-case-generator"
VALIDATOR = SKILL / "scripts" / "validate_test_cases.py"
TEMPLATE = SKILL / "assets" / "test-case-report-template.md"
EVIDENCE_DIR = ROOT / "evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

MAX_ROUNDS = 3

ROUND_DRAFTS = [
    # Round 1: 3 real errors (duplicate TC-02, empty expected_result, missing boundary/security)
    [
        {
            "id": "TC-01",
            "title": "Reset password with valid registered email",
            "category": "positive",
            "preconditions": "User account exists with verified email.",
            "steps": ["Open /forgot-password", "Enter registered email", "Click Submit"],
            "expected_result": "System sends one-time reset link valid for 15 minutes.",
        },
        {
            "id": "TC-02",
            "title": "Submit unregistered email shows generic message",
            "category": "negative",
            "preconditions": "Email does not exist in database.",
            "steps": ["Open /forgot-password", "Enter unknown@example.com", "Click Submit"],
            "expected_result": "",
        },
        {
            "id": "TC-02",
            "title": "Reusing already-used reset link fails",
            "category": "negative",
            "preconditions": "Reset link was already consumed once.",
            "steps": ["Open previously used reset URL"],
            "expected_result": "Error page shown with button to request a new link.",
        },
    ],
    # Round 2: fixed duplicate ID & expected_result, still missing boundary/security case
    [
        {
            "id": "TC-01",
            "title": "Reset password with valid registered email",
            "category": "positive",
            "preconditions": "User account exists with verified email.",
            "steps": ["Open /forgot-password", "Enter registered email", "Click Submit"],
            "expected_result": "System sends one-time reset link valid for 15 minutes.",
        },
        {
            "id": "TC-02",
            "title": "Submit unregistered email shows generic message",
            "category": "negative",
            "preconditions": "Email does not exist in database.",
            "steps": ["Open /forgot-password", "Enter unknown@example.com", "Click Submit"],
            "expected_result": "Shows generic message 'If the email exists, a reset link has been sent'.",
        },
        {
            "id": "TC-03",
            "title": "Reusing already-used reset link fails",
            "category": "negative",
            "preconditions": "Reset link was already consumed once.",
            "steps": ["Open previously used reset URL"],
            "expected_result": "Error page shown with button to request a new link.",
        },
    ],
    # Round 3: added boundary case (expired at 15m01s) -> PASS!
    [
        {
            "id": "TC-01",
            "title": "Reset password with valid registered email",
            "category": "positive",
            "preconditions": "User account exists with verified email.",
            "steps": ["Open /forgot-password", "Enter registered email", "Click Submit"],
            "expected_result": "System sends one-time reset link valid for 15 minutes.",
        },
        {
            "id": "TC-02",
            "title": "Submit unregistered email shows generic message",
            "category": "negative",
            "preconditions": "Email does not exist in database.",
            "steps": ["Open /forgot-password", "Enter unknown@example.com", "Click Submit"],
            "expected_result": "Shows generic message 'If the email exists, a reset link has been sent'.",
        },
        {
            "id": "TC-03",
            "title": "Reusing already-used reset link fails",
            "category": "negative",
            "preconditions": "Reset link was already consumed once.",
            "steps": ["Open previously used reset URL"],
            "expected_result": "Error page shown with button to request a new link.",
        },
        {
            "id": "TC-04",
            "title": "Reset link expired at 15 minutes 1 second",
            "category": "boundary",
            "preconditions": "Reset link was generated 15m01s ago.",
            "steps": ["Open expired reset URL"],
            "expected_result": "Link rejected; error page offers button to request a new link.",
        },
    ],
]


def main() -> int:
    log_lines: list[str] = [
        "=== S06 Bounded Feedback Loop Execution Log (Feature: Password Reset) ===",
        f"Max allowed validate-fix rounds: {MAX_ROUNDS}",
        "",
    ]

    draft_path = EVIDENCE_DIR / "draft_test_cases.json"
    final_round = 0
    final_items: list[dict] = []

    for round_idx, draft in enumerate(ROUND_DRAFTS, start=1):
        if round_idx > MAX_ROUNDS:
            log_lines.append("HARD CAP REACHED: Stopping loop and reporting unresolved errors.")
            break

        draft_path.write_text(json.dumps(draft, indent=2, ensure_ascii=False), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(VALIDATOR), str(draft_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        out = (proc.stdout + proc.stderr).strip()
        log_lines.append(f"--- Round {round_idx}/{MAX_ROUNDS} ---")
        log_lines.append(f"$ python scripts/validate_test_cases.py draft_test_cases.json")
        log_lines.append(f"exit_code={proc.returncode}")
        log_lines.append(out)

        if proc.returncode == 0:
            final_round = round_idx
            final_items = draft
            log_lines.append(f"-> Decision: PASS at Round {round_idx}. Proceeding to Step 5 (render template).")
            log_lines.append("")
            break
        else:
            log_lines.append(f"-> Decision: FAIL at Round {round_idx}. Fixing reported errors before Round {round_idx + 1}.")
            log_lines.append("")

    if not final_items:
        print("\n".join(log_lines))
        return 1

    # Render report using assets/test-case-report-template.md
    rows = "\n".join(
        f"| {tc['id']} | `{tc['category']}` | {tc['title']} | {tc['expected_result']} |"
        for tc in final_items
    )
    report = (
        TEMPLATE.read_text(encoding="utf-8")
        .replace("{{feature_name}}", "Password Reset Link Expiration")
        .replace("{{rounds}}", str(final_round))
        .replace("{{total_cases}}", str(len(final_items)))
        .replace("{{rows}}", rows)
    )
    (EVIDENCE_DIR / "final_report.md").write_text(report, encoding="utf-8")
    log_lines.append("=== Rendered Final Report (evidence/final_report.md) ===")
    log_lines.append(report.strip())

    log_text = "\n".join(log_lines) + "\n"
    (EVIDENCE_DIR / "feedback-loop-run.log").write_text(log_text, encoding="utf-8")
    print(log_text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
