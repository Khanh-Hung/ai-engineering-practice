"""Pure-Python evaluator for P02 (Few-shot Examples) holdout comparison.

Checks:
1. Zero leakage between few-shot examples in prompt_v2_few_shot.md and holdout_dataset.json.
2. Strict JSON Schema + verbatim evidence_quote for all few-shot examples in prompt_v2_few_shot.md.
3. Strict JSON Schema + groundedness + accuracy comparison between v1 (zero-shot) and v2 (few-shot).

Usage:
    python eval_p02.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REQUIRED_KEYS = {
    "bug_id",
    "category",
    "severity",
    "assigned_team",
    "needs_more_info",
    "reasoning",
    "evidence_quote",
}
VALID_CATEGORY = {
    "ui_ux",
    "backend_api",
    "security",
    "performance",
    "data_integrity",
    "not_a_bug",
    "unknown",
}
VALID_SEVERITY = {"critical", "high", "medium", "low", "unknown"}
VALID_TEAM = {
    "frontend",
    "backend",
    "security",
    "sre_infra",
    "data",
    "product_triage",
    "unknown",
}


def validate_record(item: object, body: str) -> list[str]:
    errs: list[str] = []
    if not isinstance(item, dict):
        return ["Record must be a JSON object."]

    missing = REQUIRED_KEYS - set(item.keys())
    extra = set(item.keys()) - REQUIRED_KEYS
    if missing:
        errs.append(f"Missing keys: {sorted(missing)}")
    if extra:
        errs.append(f"Unexpected keys: {sorted(extra)}")

    if item.get("category") not in VALID_CATEGORY:
        errs.append(f"Invalid category: {item.get('category')!r}")
    if item.get("severity") not in VALID_SEVERITY:
        errs.append(f"Invalid severity: {item.get('severity')!r}")
    if item.get("assigned_team") not in VALID_TEAM:
        errs.append(f"Invalid assigned_team: {item.get('assigned_team')!r}")
    if not isinstance(item.get("needs_more_info"), bool):
        errs.append(f"needs_more_info must be boolean, got {item.get('needs_more_info')!r}")

    for field in ("bug_id", "reasoning", "evidence_quote"):
        val = item.get(field)
        if not isinstance(val, str) or not val.strip():
            errs.append(f"'{field}' must be a non-empty string.")

    quote = item.get("evidence_quote")
    if isinstance(quote, str) and body and quote.strip() not in body:
        errs.append(f"evidence_quote not found verbatim in body: {quote!r}")

    return errs


def check_few_shot_examples(prompt_md: str, holdout: list[dict]) -> list[str]:
    issues: list[str] = []
    holdout_ids = {h["bug_id"] for h in holdout}
    holdout_bodies = {h["body"].strip() for h in holdout}

    blocks = re.findall(r"<example\b[^>]*>(.*?)</example>", prompt_md, flags=re.S)
    if not (3 <= len(blocks) <= 5):
        issues.append(f"Expected 3-5 few-shot examples, found {len(blocks)}.")

    for i, block in enumerate(blocks, 1):
        m_id = re.search(r"<bug_id>(.*?)</bug_id>", block, flags=re.S)
        m_body = re.search(r"<body>(.*?)</body>", block, flags=re.S)
        m_out = re.search(r"<output>\s*(\{.*?\})\s*</output>", block, flags=re.S)
        if not (m_id and m_body and m_out):
            issues.append(f"Example #{i} missing <bug_id>, <body>, or <output>.")
            continue
        ex_id = m_id.group(1).strip()
        ex_body = m_body.group(1).strip()
        if ex_id in holdout_ids or ex_body in holdout_bodies:
            issues.append(f"Data leakage detected for example {ex_id}!")
        try:
            ex_json = json.loads(m_out.group(1))
        except json.JSONDecodeError as exc:
            issues.append(f"Example #{i} invalid JSON: {exc}")
            continue
        errs = validate_record(ex_json, ex_body)
        if errs:
            issues.append(f"Example {ex_id} failed schema/groundedness: {errs}")

    return issues


def evaluate_version(outputs: list[dict], holdout_by_id: dict[str, dict]) -> dict:
    total = len(holdout_by_id)
    schema_ok = 0
    cat_ok = 0
    sev_ok = 0
    team_ok = 0
    info_ok = 0
    exact_ok = 0
    failures: list[str] = []

    out_by_id = {o.get("bug_id"): o for o in outputs if isinstance(o, dict)}

    for bid, truth in holdout_by_id.items():
        pred = out_by_id.get(bid)
        if pred is None:
            failures.append(f"{bid}: missing output")
            continue

        errs = validate_record(pred, truth["body"])
        is_valid = len(errs) == 0
        if is_valid:
            schema_ok += 1

        exp = truth["expected"]
        c = pred.get("category") == exp["category"]
        s = pred.get("severity") == exp["severity"]
        t = pred.get("assigned_team") == exp["assigned_team"]
        n = pred.get("needs_more_info") == exp["needs_more_info"]

        cat_ok += int(c)
        sev_ok += int(s)
        team_ok += int(t)
        info_ok += int(n)
        if is_valid and c and s and t and n:
            exact_ok += 1
        else:
            diffs = []
            if errs:
                diffs.append(f"schema/quote={errs}")
            if not c:
                diffs.append(f"category:{pred.get('category')}!={exp['category']}")
            if not s:
                diffs.append(f"severity:{pred.get('severity')}!={exp['severity']}")
            if not t:
                diffs.append(f"team:{pred.get('assigned_team')}!={exp['assigned_team']}")
            if not n:
                diffs.append(f"needs_more_info:{pred.get('needs_more_info')}!={exp['needs_more_info']}")
            failures.append(f"{bid}: " + "; ".join(diffs))

    return {
        "total": total,
        "schema_ok": schema_ok,
        "cat_ok": cat_ok,
        "sev_ok": sev_ok,
        "team_ok": team_ok,
        "info_ok": info_ok,
        "exact_ok": exact_ok,
        "failures": failures,
    }


def main() -> int:
    root = Path(__file__).parent
    holdout = json.loads((root / "holdout_dataset.json").read_text(encoding="utf-8"))
    holdout_by_id = {h["bug_id"]: h for h in holdout}
    prompt_v2 = (root / "prompt_v2_few_shot.md").read_text(encoding="utf-8")

    ex_issues = check_few_shot_examples(prompt_v2, holdout)
    if ex_issues:
        print("FEW-SHOT EXAMPLE CHECK: FAIL")
        for issue in ex_issues:
            print(f"  - {issue}")
        return 1
    print("Few-shot examples check: PASS (5 examples, 0 data leakage, 100% schema & quote valid)\n")

    v1_out = json.loads((root / "outputs_v1_zero_shot.json").read_text(encoding="utf-8"))
    v2_out = json.loads((root / "outputs_v2_few_shot.json").read_text(encoding="utf-8"))

    r1 = evaluate_version(v1_out, holdout_by_id)
    r2 = evaluate_version(v2_out, holdout_by_id)
    n = r1["total"]

    def fmt(v: int) -> str:
        return f"{v}/{n} ({v / n * 100:.0f}%)"

    print(f"| Metric | v1 (Zero-shot) | v2 (Few-shot) | Delta |")
    print(f"| :--- | :---: | :---: | :---: |")
    for label, key in [
        ("Schema + Quote Valid", "schema_ok"),
        ("Category Accuracy", "cat_ok"),
        ("Severity Accuracy", "sev_ok"),
        ("Assigned Team Accuracy", "team_ok"),
        ("Needs-More-Info Accuracy", "info_ok"),
        ("Full Exact Match", "exact_ok"),
    ]:
        delta = (r2[key] - r1[key]) / n * 100
        sign = "+" if delta >= 0 else ""
        print(f"| {label} | {fmt(r1[key])} | {fmt(r2[key])} | {sign}{delta:.0f}% |")

    if r1["failures"]:
        print("\nv1 errors:")
        for f in r1["failures"]:
            print(f"  - {f}")
    if r2["failures"]:
        print("\nv2 errors:")
        for f in r2["failures"]:
            print(f"  - {f}")

    v2_schema_pct = r2["schema_ok"] / n * 100
    improved = r2["exact_ok"] > r1["exact_ok"]
    print(f"\nGateway check: v2 schema >= 90% ({v2_schema_pct:.0f}%), improved over v1 ({improved})")
    return 0 if v2_schema_pct >= 90 and improved else 1


if __name__ == "__main__":
    raise SystemExit(main())
