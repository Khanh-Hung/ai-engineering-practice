"""Mục 7 (PE 12): Structured output with escape-hatch (`cannot_extract`) + code-level range & business rules.

Demonstrates why JSON Schema alone is NOT enough:
- Schema validates structure/types and supports an explicit escape-hatch (`status: "cannot_extract"`).
- Code STILL enforces numeric ranges and cross-field business rules (`discount_pct` in 0..50,
  `amount > 0`, `end_date >= start_date`, currency allow-list).

Usage:
    python 07_structured_output_business_rules.py
"""

from __future__ import annotations

from datetime import date

VALID_STATUS = {"extracted", "cannot_extract"}
ALLOWED_CURRENCIES = {"VND", "USD"}
REQUIRED_KEYS = {
    "status",
    "reason",
    "amount",
    "currency",
    "discount_pct",
    "start_date",
    "end_date",
}


def validate_schema_only(record: dict) -> list[str]:
    """Layer 1: Structural & type check (what JSON Schema enforces)."""
    errs: list[str] = []
    if set(record.keys()) != REQUIRED_KEYS:
        errs.append(f"Key mismatch: expected {sorted(REQUIRED_KEYS)}, got {sorted(record.keys())}")
    if record.get("status") not in VALID_STATUS:
        errs.append(f"Invalid status: {record.get('status')!r}")
    if record.get("status") == "extracted":
        if not isinstance(record.get("amount"), (int, float)):
            errs.append("'amount' must be number")
        if not isinstance(record.get("discount_pct"), (int, float)):
            errs.append("'discount_pct' must be number")
        if not isinstance(record.get("currency"), str):
            errs.append("'currency' must be string")
    return errs


def validate_business_rules(record: dict) -> list[str]:
    """Layer 2: Range & cross-field business rules enforced in CODE."""
    errs: list[str] = []
    if record.get("status") == "cannot_extract":
        if not isinstance(record.get("reason"), str) or not record["reason"].strip():
            errs.append("Escape-hatch 'cannot_extract' requires a non-empty 'reason'.")
        return errs

    amount = record["amount"]
    discount = record["discount_pct"]
    currency = record["currency"]

    if amount <= 0:
        errs.append(f"Business rule violation: amount ({amount}) must be > 0.")
    if not (0 <= discount <= 50):
        errs.append(f"Business rule violation: discount_pct ({discount}) must be within [0, 50].")
    if currency not in ALLOWED_CURRENCIES:
        errs.append(f"Business rule violation: currency {currency!r} not in {sorted(ALLOWED_CURRENCIES)}.")

    try:
        d_start = date.fromisoformat(record["start_date"])
        d_end = date.fromisoformat(record["end_date"])
        if d_end < d_start:
            errs.append(f"Business rule violation: end_date ({d_end}) < start_date ({d_start}).")
    except (TypeError, ValueError) as exc:
        errs.append(f"Invalid ISO date format: {exc}")

    return errs


def main() -> int:
    test_cases = [
        (
            "Valid promotion record",
            {
                "status": "extracted",
                "reason": "",
                "amount": 500000,
                "currency": "VND",
                "discount_pct": 15,
                "start_date": "2026-12-01",
                "end_date": "2026-12-31",
            },
            True,
        ),
        (
            "Escape-hatch: unreadable/incomplete invoice -> cannot_extract",
            {
                "status": "cannot_extract",
                "reason": "Source text has no price or validity dates.",
                "amount": None,
                "currency": None,
                "discount_pct": None,
                "start_date": None,
                "end_date": None,
            },
            True,
        ),
        (
            "Passes JSON schema types, FAILS code business rules (discount 120%, end < start)",
            {
                "status": "extracted",
                "reason": "",
                "amount": 250000,
                "currency": "VND",
                "discount_pct": 120,
                "start_date": "2026-12-31",
                "end_date": "2026-12-01",
            },
            False,
        ),
    ]

    all_ok = True
    for name, payload, expected_valid in test_cases:
        s_errs = validate_schema_only(payload)
        b_errs = validate_business_rules(payload) if not s_errs else []
        is_valid = (len(s_errs) == 0) and (len(b_errs) == 0)
        matched = is_valid == expected_valid
        all_ok = all_ok and matched
        print(
            f"[{'PASS' if matched else 'FAIL'}] {name}\n"
            f"       schema_errs={s_errs} | business_rule_errs={b_errs}"
        )

    print(f"\nItem 7 Check: {'PASS' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
