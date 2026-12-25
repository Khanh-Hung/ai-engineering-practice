"""Pure-Python validator for M1 · P01 ExtractedAcceptanceCriteria outputs.

Usage:
    python validate.py outputs_p01.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REQUIRED_TOP = {"ticket_id", "summary", "status", "acceptance_criteria", "open_questions"}
VALID_STATUS = {"ready", "needs_clarification"}
REQUIRED_AC = {"id", "type", "statement", "source_quote"}
VALID_AC_TYPE = {"functional", "validation", "security", "performance", "unknown"}


def validate_item(item: object, dataset_by_id: dict[str, dict]) -> list[str]:
    errors: list[str] = []
    if not isinstance(item, dict):
        return ["Top-level item must be a JSON object."]

    missing = REQUIRED_TOP - set(item.keys())
    extra = set(item.keys()) - REQUIRED_TOP
    if missing:
        errors.append(f"Missing keys: {sorted(missing)}")
    if extra:
        errors.append(f"Unexpected keys (additionalProperties=false): {sorted(extra)}")

    tid = item.get("ticket_id")
    if not isinstance(tid, str) or not tid.strip():
        errors.append("'ticket_id' must be a non-empty string.")
        ticket_body = ""
    else:
        ticket_body = dataset_by_id.get(tid, {}).get("body", "")

    if not isinstance(item.get("summary"), str) or not item["summary"].strip():
        errors.append("'summary' must be a non-empty string.")

    status = item.get("status")
    if status not in VALID_STATUS:
        errors.append(f"'status' must be one of {sorted(VALID_STATUS)}, got {status!r}.")

    acs = item.get("acceptance_criteria")
    if not isinstance(acs, list):
        errors.append("'acceptance_criteria' must be an array.")
    else:
        for i, ac in enumerate(acs):
            if not isinstance(ac, dict):
                errors.append(f"acceptance_criteria[{i}] must be an object.")
                continue
            ac_missing = REQUIRED_AC - set(ac.keys())
            ac_extra = set(ac.keys()) - REQUIRED_AC
            if ac_missing:
                errors.append(f"acceptance_criteria[{i}] missing keys: {sorted(ac_missing)}")
            if ac_extra:
                errors.append(f"acceptance_criteria[{i}] unexpected keys: {sorted(ac_extra)}")
            if ac.get("type") not in VALID_AC_TYPE:
                errors.append(
                    f"acceptance_criteria[{i}].type must be one of {sorted(VALID_AC_TYPE)}, got {ac.get('type')!r}."
                )
            for field in ("id", "statement", "source_quote"):
                if not isinstance(ac.get(field), str) or not ac[field].strip():
                    errors.append(f"acceptance_criteria[{i}].{field} must be a non-empty string.")
            quote = ac.get("source_quote")
            if isinstance(quote, str) and ticket_body and quote.strip() not in ticket_body:
                errors.append(
                    f"acceptance_criteria[{i}].source_quote not found verbatim in {tid} body: {quote!r}"
                )

    oq = item.get("open_questions")
    if not isinstance(oq, list) or not all(isinstance(q, str) for q in oq):
        errors.append("'open_questions' must be an array of strings.")

    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python validate.py <outputs_p01.json>")
        return 2

    out_path = Path(sys.argv[1])
    dataset_path = Path(__file__).with_name("dataset.json")

    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    dataset_by_id = {d["ticket_id"]: d for d in dataset}

    try:
        raw = json.loads(out_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"FAIL: invalid JSON -> {exc}")
        return 1

    if isinstance(raw, dict):
        items = list(raw.values())
    elif isinstance(raw, list):
        items = raw
    else:
        print("FAIL: root must be a JSON array or object mapping ticket_id -> result.")
        return 1

    passed = 0
    for idx, item in enumerate(items):
        tid = item.get("ticket_id", f"index-{idx}") if isinstance(item, dict) else f"index-{idx}"
        errs = validate_item(item, dataset_by_id)
        if not errs:
            passed += 1
            print(f"[PASS] {tid}")
        else:
            print(f"[FAIL] {tid}")
            for e in errs:
                print(f"  - {e}")

    total = len(items)
    pct = (passed / total * 100) if total else 0.0
    print(f"\nScore: {passed}/{total} ({pct:.0f}%) — Gateway target: >= 90%")
    return 0 if total > 0 and pct >= 90 else 1


if __name__ == "__main__":
    raise SystemExit(main())
