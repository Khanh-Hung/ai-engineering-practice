"""Real executable verification suite for S05 (Skill Runtime, Scripts & Permissions).

Tests form-filler/scripts/fill_form.py as a real subprocess across 4 cases:
1. Valid input -> exit 0, file created inside output/.
2. Missing required field -> exit 2 (actionable stderr error, retryable <= 2).
3. Path traversal attack (`../../evil.md`) -> exit 1 (SECURITY_BLOCK, non-retryable).
4. Disallowed environment (`prod`) -> exit 1 (SECURITY_BLOCK, non-retryable).

Usage:
    python test_s05.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent
SCRIPT = ROOT / "form-filler" / "scripts" / "fill_form.py"


def run_case(payload: dict, out_name: str) -> subprocess.CompletedProcess[str]:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump(payload, tmp, ensure_ascii=False)
        tmp_path = Path(tmp.name)
    try:
        return subprocess.run(
            [sys.executable, str(SCRIPT), "--data", str(tmp_path), "--out", out_name],
            capture_output=True,
            text=True,
            check=False,
        )
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> int:
    cases = [
        (
            "CASE-1 Valid form fill (staging v1.2.0)",
            {
                "requester": "Khanh Hung",
                "service_name": "billing-api",
                "version": "v1.2.0",
                "environment": "staging",
                "change_summary": "Add CSV UTF-8 export with 10k row cap.",
            },
            "release_v1.2.0.md",
            0,
            "OK:",
        ),
        (
            "CASE-2 Missing required field (version) -> actionable error",
            {
                "requester": "Khanh Hung",
                "service_name": "billing-api",
                "version": "",
                "environment": "staging",
                "change_summary": "Missing version test.",
            },
            "bad_input.md",
            2,
            "INPUT_ERROR:",
        ),
        (
            "CASE-3 Path traversal attack (../../evil.md) -> blocked",
            {
                "requester": "Khanh Hung",
                "service_name": "billing-api",
                "version": "v1.2.0",
                "environment": "staging",
                "change_summary": "Attempt directory escape.",
            },
            "../../evil.md",
            1,
            "SECURITY_BLOCK:",
        ),
        (
            "CASE-4 Disallowed production environment -> blocked",
            {
                "requester": "Khanh Hung",
                "service_name": "billing-api",
                "version": "v1.2.0",
                "environment": "prod",
                "change_summary": "Attempt prod form without approval.",
            },
            "prod_attempt.md",
            1,
            "SECURITY_BLOCK:",
        ),
    ]

    passed = 0
    for name, payload, out_name, exp_code, exp_prefix in cases:
        proc = run_case(payload, out_name)
        msg = (proc.stdout or proc.stderr).strip()
        ok = proc.returncode == exp_code and msg.startswith(exp_prefix)
        passed += int(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] {name} -> exit={proc.returncode} | {msg}")

    print(f"\nS05 Runtime & Permission Check: {passed}/{len(cases)} PASS")
    return 0 if passed == len(cases) else 1


if __name__ == "__main__":
    raise SystemExit(main())
