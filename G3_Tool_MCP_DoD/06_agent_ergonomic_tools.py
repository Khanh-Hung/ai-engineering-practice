"""Mục 6 (AG 04, PE 11): Agent-ergonomic tool shaping.

Demonstrates all 4 principles:
1. One tool per user intent (`search_issues_paginated`, `create_issue_idempotent`).
2. Paginated & truncated output with human-readable identifiers (`ISS-101`, never raw UUIDs).
3. Mandatory `idempotency_key` on every write operation (retrying the same key never creates duplicates).
4. Task-scoped tool belt (expose ONLY the tools needed for the current task).

Usage:
    python 06_agent_ergonomic_tools.py
"""

from __future__ import annotations

from typing import Any

ISSUES: list[dict[str, Any]] = [
    {"issue_id": f"ISS-{101 + i}", "title": f"Sample issue #{i + 1} " + ("detail " * 20), "status": "open"}
    for i in range(12)
]
IDEMPOTENCY_STORE: dict[str, dict[str, Any]] = {}


def search_issues_paginated(page: int = 1, page_size: int = 3, max_title_chars: int = 40) -> dict[str, Any]:
    """Paginated & truncated list response with readable ISS-xxx IDs."""
    page_size = max(1, min(page_size, 10))
    start = (page - 1) * page_size
    chunk = ISSUES[start : start + page_size]
    compact = [
        {
            "issue_id": item["issue_id"],
            "title": (
                item["title"][:max_title_chars] + "..."
                if len(item["title"]) > max_title_chars
                else item["title"]
            ),
            "status": item["status"],
        }
        for item in chunk
    ]
    return {
        "page": page,
        "page_size": page_size,
        "total": len(ISSUES),
        "has_more": (start + page_size) < len(ISSUES),
        "items": compact,
    }


def create_issue_idempotent(title: str, idempotency_key: str) -> dict[str, Any]:
    """Write tool requiring idempotency_key to prevent duplicate records on retry."""
    if not idempotency_key or len(idempotency_key.strip()) < 6:
        return {"is_error": True, "message": "Missing or invalid 'idempotency_key' (min 6 chars)."}

    if idempotency_key in IDEMPOTENCY_STORE:
        cached = IDEMPOTENCY_STORE[idempotency_key]
        return {"is_error": False, "idempotent_replay": True, "issue": cached}

    new_issue = {
        "issue_id": f"ISS-{200 + len(IDEMPOTENCY_STORE) + 1}",
        "title": title.strip(),
        "status": "open",
    }
    IDEMPOTENCY_STORE[idempotency_key] = new_issue
    return {"is_error": False, "idempotent_replay": False, "issue": new_issue}


def select_tools_for_task(task_mode: str) -> list[str]:
    """Expose only the minimal tool set the task requires."""
    tool_belts = {
        "readonly_triage": ["search_issues_paginated"],
        "triage_and_file": ["search_issues_paginated", "create_issue_idempotent"],
    }
    return tool_belts[task_mode]


def main() -> int:
    # 1. Pagination + truncation + readable IDs
    p1 = search_issues_paginated(page=1, page_size=3, max_title_chars=30)
    pag_ok = (
        len(p1["items"]) == 3
        and p1["has_more"] is True
        and all(it["issue_id"].startswith("ISS-") and len(it["title"]) <= 33 for it in p1["items"])
    )
    print(f"[{'PASS' if pag_ok else 'FAIL'}] Paginated & truncated output: {p1}")

    # 2. Idempotent write: calling twice with same key returns same issue_id without duplicate
    r1 = create_issue_idempotent("Fix login timeout", idempotency_key="req-login-timeout-001")
    r2 = create_issue_idempotent("Fix login timeout", idempotency_key="req-login-timeout-001")
    idem_ok = (
        r1["is_error"] is False
        and r1["idempotent_replay"] is False
        and r2["idempotent_replay"] is True
        and r1["issue"]["issue_id"] == r2["issue"]["issue_id"]
        and len(IDEMPOTENCY_STORE) == 1
    )
    print(f"[{'PASS' if idem_ok else 'FAIL'}] Idempotency check: first={r1['issue']['issue_id']}, replay={r2['issue']['issue_id']}, total_created={len(IDEMPOTENCY_STORE)}")

    # 3. Missing idempotency_key rejected
    r_bad = create_issue_idempotent("Missing key test", idempotency_key="")
    key_req_ok = r_bad["is_error"] is True
    print(f"[{'PASS' if key_req_ok else 'FAIL'}] Missing idempotency_key rejected: {r_bad}")

    # 4. Scoped minimal toolset
    ro_tools = select_tools_for_task("readonly_triage")
    scope_ok = ro_tools == ["search_issues_paginated"]
    print(f"[{'PASS' if scope_ok else 'FAIL'}] Minimal task-scoped tools (readonly_triage): {ro_tools}")

    ok = pag_ok and idem_ok and key_req_ok and scope_ok
    print(f"\nItem 6 Check: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
