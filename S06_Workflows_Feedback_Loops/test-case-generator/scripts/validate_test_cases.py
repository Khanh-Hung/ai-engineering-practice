"""Deterministic validator for `test-case-generator` skill (S06).

Checks:
1. Valid JSON array with >= 3 test cases.
2. Required keys per item: id, title, category, preconditions, steps, expected_result (no extra keys).
3. Unique IDs matching ^TC-\\d{2,3}$.
4. Valid category in {positive, negative, boundary, security}.
5. Coverage gate: must include at least 1 positive, 1 negative, and 1 boundary-or-security case.

Usage:
    python scripts/validate_test_cases.py draft.json
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REQUIRED_KEYS = {"id", "title", "category", "preconditions", "steps", "expected_result"}
VALID_CATEGORIES = {"positive", "negative", "boundary", "security"}
ID_RE = re.compile(r"^TC-\d{2,3}$")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_test_cases.py <draft.json>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    if not path.is_file():
        print(f"ERROR: File not found: {path}", file=sys.stderr)
        return 1

    try:
        items = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"ERROR: Invalid JSON: {exc}", file=sys.stderr)
        return 1

    if not isinstance(items, list) or len(items) < 3:
        print("ERROR: Root must be a JSON array with at least 3 test cases.", file=sys.stderr)
        return 1

    errors: list[str] = []
    seen_ids: set[str] = set()
    categories_present: set[str] = set()

    for idx, tc in enumerate(items):
        if not isinstance(tc, dict):
            errors.append(f"Item[{idx}] must be an object.")
            continue
        missing = REQUIRED_KEYS - set(tc.keys())
        extra = set(tc.keys()) - REQUIRED_KEYS
        if missing:
            errors.append(f"Item[{idx}] missing keys: {sorted(missing)}")
        if extra:
            errors.append(f"Item[{idx}] unexpected keys: {sorted(extra)}")

        tc_id = tc.get("id", "")
        if not isinstance(tc_id, str) or not ID_RE.match(tc_id):
            errors.append(f"Item[{idx}].id invalid: {tc_id!r} (expected TC-01..TC-999)")
        elif tc_id in seen_ids:
            errors.append(f"Duplicate test case id: {tc_id}")
        else:
            seen_ids.add(tc_id)

        cat = tc.get("category")
        if cat not in VALID_CATEGORIES:
            errors.append(f"{tc_id or idx}: invalid category {cat!r}")
        else:
            categories_present.add(cat)

        for field in ("title", "preconditions", "expected_result"):
            val = tc.get(field)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"{tc_id or idx}: '{field}' must be a non-empty string.")

        steps = tc.get("steps")
        if not isinstance(steps, list) or not steps or not all(isinstance(s, str) and s.strip() for s in steps):
            errors.append(f"{tc_id or idx}: 'steps' must be a non-empty array of strings.")

    if "positive" not in categories_present:
        errors.append("Coverage error: missing at least one 'positive' test case.")
    if "negative" not in categories_present:
        errors.append("Coverage error: missing at least one 'negative' test case.")
    if not ({"boundary", "security"} & categories_present):
        errors.append("Coverage error: missing at least one 'boundary' or 'security' test case.")

    if errors:
        print(f"VALIDATION_FAIL ({len(errors)} error(s)):")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"VALIDATION_PASS ({len(items)} test cases, categories={sorted(categories_present)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
