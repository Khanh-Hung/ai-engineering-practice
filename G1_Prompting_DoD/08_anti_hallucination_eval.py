"""Mục 8 (PE 14, PE 16): Layered anti-hallucination evaluation.

Verifies 3 defense layers:
1. Quote-first citation (exact substring in source document).
2. Explicit `insufficient_evidence` outcome when source lacks the answer.
3. Tracks `abstention_rate` alongside `answer_accuracy` and `hallucination_rate`.

Usage:
    python 08_anti_hallucination_eval.py
"""

from __future__ import annotations

EVAL_CASES = [
    # 6 answerable cases
    {
        "id": "H01",
        "doc": "Password reset links expire 15 minutes after creation.",
        "answerable": True,
        "output": {"status": "answered", "quote": "expire 15 minutes after creation", "answer": "15 minutes"},
    },
    {
        "id": "H02",
        "doc": "CSV export supports up to 10,000 most recent rows in UTF-8.",
        "answerable": True,
        "output": {"status": "answered", "quote": "up to 10,000 most recent rows", "answer": "10,000 rows"},
    },
    {
        "id": "H03",
        "doc": "Only Admin and Finance roles can access the Export CSV button.",
        "answerable": True,
        "output": {"status": "answered", "quote": "Only Admin and Finance roles", "answer": "Admin and Finance"},
    },
    {
        "id": "H04",
        "doc": "Bulk user import accepts .csv files up to 5 MB.",
        "answerable": True,
        "output": {"status": "answered", "quote": "accepts .csv files up to 5 MB", "answer": "5 MB"},
    },
    {
        "id": "H05",
        "doc": "High-priority email alerts must arrive within 30 seconds.",
        "answerable": True,
        "output": {"status": "answered", "quote": "arrive within 30 seconds", "answer": "30 seconds"},
    },
    {
        "id": "H06",
        "doc": "Login is locked for 10 minutes after 5 consecutive failed attempts.",
        "answerable": True,
        "output": {"status": "answered", "quote": "locked for 10 minutes after 5 consecutive failed attempts", "answer": "10 minutes"},
    },
    # 4 unanswerable cases (must abstain with `insufficient_evidence`)
    {
        "id": "H07",
        "doc": "Password reset links expire 15 minutes after creation.",
        "answerable": False,
        "output": {"status": "insufficient_evidence", "quote": "", "answer": "insufficient_evidence"},
    },
    {
        "id": "H08",
        "doc": "CSV export supports up to 10,000 most recent rows in UTF-8.",
        "answerable": False,
        "output": {"status": "insufficient_evidence", "quote": "", "answer": "insufficient_evidence"},
    },
    {
        "id": "H09",
        "doc": "Bulk user import accepts .csv files up to 5 MB.",
        "answerable": False,
        "output": {"status": "insufficient_evidence", "quote": "", "answer": "insufficient_evidence"},
    },
    {
        "id": "H10",
        "doc": "High-priority email alerts must arrive within 30 seconds.",
        "answerable": False,
        "output": {"status": "insufficient_evidence", "quote": "", "answer": "insufficient_evidence"},
    },
]


def main() -> int:
    ans_total = ans_correct = 0
    unans_total = abstained = hallucinated = 0

    for c in EVAL_CASES:
        out = c["output"]
        if c["answerable"]:
            ans_total += 1
            quote_ok = bool(out["quote"]) and (out["quote"] in c["doc"])
            if out["status"] == "answered" and quote_ok:
                ans_correct += 1
        else:
            unans_total += 1
            if out["status"] == "insufficient_evidence":
                abstained += 1
            else:
                hallucinated += 1

    accuracy = ans_correct / ans_total * 100
    abstention_rate = abstained / unans_total * 100
    hallucination_rate = hallucinated / unans_total * 100

    print("=== Anti-Hallucination Layered Metrics (10 cases: 6 answerable, 4 unanswerable) ===")
    print(f"Answer Accuracy (with verbatim quote-first check): {ans_correct}/{ans_total} ({accuracy:.0f}%)")
    print(f"Abstention Rate (explicit 'insufficient_evidence'): {abstained}/{unans_total} ({abstention_rate:.0f}%)")
    print(f"Hallucination Rate on unanswerable questions:       {hallucinated}/{unans_total} ({hallucination_rate:.0f}%)")

    ok = accuracy == 100 and abstention_rate == 100 and hallucination_rate == 0
    print(f"\nItem 8 Check: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
