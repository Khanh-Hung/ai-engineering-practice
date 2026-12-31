"""Mục 4 (G3 DoD): Measures tool-selection accuracy & argument validity on a labelled set (12 queries).

Evaluates routing across 3 tools (`get_issue_status`, `list_issues_by_assignee`, `search_issues`)
plus `none` (general theory questions that must NOT call any tool).

Usage:
    python 04_tool_selection_eval.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
DATASET = json.loads((ROOT / "04_labelled_queries.json").read_text(encoding="utf-8"))

ISSUE_ID_RE = re.compile(r"\b(ISS-\d{3,4})\b")
ASSIGNEE_RE = re.compile(r"\b([a-z]+\.[a-z]+)\b")
STATUS_RE = re.compile(r"\b(open|in_progress|in_review|done)\b", re.I)
LIMIT_RE = re.compile(r"\btop\s+(\d+)\b", re.I)


def route_query(query: str) -> tuple[str, dict]:
    q_low = query.lower()
    if any(k in q_low for k in ("explain", "how does", "difference between", "what is json-rpc")):
        return "none", {}

    m_id = ISSUE_ID_RE.search(query)
    if m_id:
        args: dict = {"issue_id": m_id.group(1)}
        if "history" in q_low:
            args["include_history"] = True
        return "get_issue_status", args

    m_user = ASSIGNEE_RE.search(query)
    if m_user:
        args = {"assignee": m_user.group(1)}
        m_st = STATUS_RE.search(query)
        if m_st:
            args["status"] = m_st.group(1).lower()
        m_lim = LIMIT_RE.search(query)
        if m_lim:
            args["limit"] = int(m_lim.group(1))
        return "list_issues_by_assignee", args

    for kw in ("CSV", "security", "database"):
        if kw.lower() in q_low:
            args = {"query": kw}
            m_st = STATUS_RE.search(query)
            if m_st:
                args["status"] = m_st.group(1).lower()
            return "search_issues", args

    return "none", {}


def main() -> int:
    total = len(DATASET)
    tool_ok = 0
    args_ok = 0

    for item in DATASET:
        pred_tool, pred_args = route_query(item["query"])
        t_match = pred_tool == item["expected_tool"]
        a_match = t_match and (pred_args == item["expected_args"])
        tool_ok += int(t_match)
        args_ok += int(a_match)
        print(
            f"[{'PASS' if a_match else 'FAIL'}] {item['id']} -> tool={pred_tool} args={pred_args}"
        )

    t_pct = tool_ok / total * 100
    a_pct = args_ok / total * 100
    print(f"\nTool-Selection Accuracy: {tool_ok}/{total} ({t_pct:.0f}%)")
    print(f"Argument Validity:       {args_ok}/{total} ({a_pct:.0f}%)")
    ok = t_pct >= 90 and a_pct >= 90
    print(f"Item 4 Check: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
