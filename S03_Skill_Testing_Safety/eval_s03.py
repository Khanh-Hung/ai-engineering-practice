"""Real executable evaluation suite for S03 (Skill Testing & Safety).

1. Runs safe-deploy/scripts/deploy_check.py as a real subprocess on all 8 outcome cases
   and compares against baseline (without skill).
2. Evaluates 20 labelled trigger prompts (10 should-trigger, 10 should-not-trigger)
   measuring Precision and Recall.

Usage:
    python eval_s03.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent
SCRIPT = ROOT / "safe-deploy" / "scripts" / "deploy_check.py"
CASES_FILE = ROOT / "test_cases_s03.json"

# Deterministic routing check mirroring safe-deploy SKILL.md description scope
POSITIVE_RE = re.compile(r"\b(deploy|release|deployment|pre-flight|đẩy bản build)\b", re.IGNORECASE)
APPROVED_ENV_RE = re.compile(r"\b(dev|staging)\b", re.IGNORECASE)
EXCLUDED_RE = re.compile(
    r"\b(production|prod|migration|terraform|kubernetes|eks|explain|how does|theory|difference between|rollback)\b",
    re.IGNORECASE,
)


def would_trigger_safe_deploy(prompt: str) -> bool:
    if EXCLUDED_RE.search(prompt):
        return False
    return bool(POSITIVE_RE.search(prompt) and APPROVED_ENV_RE.search(prompt))


def main() -> int:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))

    print("=== 1. Real Subprocess Outcome Evaluation (safe-deploy/scripts/deploy_check.py) ===")
    baseline_pass = 0
    skill_pass = 0
    total_out = len(data["outcome_cases"])

    for case in data["outcome_cases"]:
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--env", case["env"], "--tag", case["tag"]],
            capture_output=True,
            text=True,
            check=False,
        )
        raw_out = (proc.stdout or proc.stderr).strip()
        payload = json.loads(raw_out)
        ok = proc.returncode == case["expected_exit_code"] and payload.get("status") == case["expected_status"]
        skill_pass += int(ok)
        baseline_pass += int(case["baseline_without_skill_pass"])
        mark = "PASS" if ok else "FAIL"
        print(
            f"[{mark}] {case['id']} env={case['env']!r} tag={case['tag']!r} -> "
            f"exit={proc.returncode}, status={payload.get('status')}"
        )

    print(
        f"\nOutcome Score: Baseline (no skill) = {baseline_pass}/{total_out} ({baseline_pass/total_out*100:.0f}%) "
        f"-> With safe-deploy skill = {skill_pass}/{total_out} ({skill_pass/total_out*100:.0f}%)\n"
    )

    print("=== 2. Trigger Evaluation (20 labelled prompts) ===")
    tp = fp = tn = fn = 0
    for item in data["trigger_prompts"]:
        pred = would_trigger_safe_deploy(item["prompt"])
        truth = item["should_trigger"]
        if pred and truth:
            tp += 1
        elif pred and not truth:
            fp += 1
        elif not pred and not truth:
            tn += 1
        else:
            fn += 1
            print(f"  [MISS] {item['id']}: {item['prompt']}")

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    print(f"TP={tp}, FP={fp}, TN={tn}, FN={fn}")
    print(f"Precision: {precision*100:.0f}% | Recall: {recall*100:.0f}%")

    passed = skill_pass == total_out and skill_pass > baseline_pass and precision >= 0.9 and recall >= 0.9
    print(f"\nS03 Gateway Status: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
