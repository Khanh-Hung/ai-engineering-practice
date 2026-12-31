"""Real JSON-RPC 2.0 MCP Server over `stdio` — Issue Search MCP Server (T02).

Implements:
- Lifecycle & capability negotiation: `initialize`, `notifications/initialized`
- All 3 MCP server primitives:
  1. Tools: `search_issues`, `get_issue`
  2. Resources: `issues://schema`, `issues://stats`
  3. Prompts: `triage_issue`
- Crucial `stdio` rule: ALL diagnostic logs go strictly to `sys.stderr`;
  `sys.stdout` carries ONLY valid newline-delimited JSON-RPC 2.0 frames.

Usage (normally launched by an MCP Client / Host via stdio):
    python issue_mcp_server.py
"""

from __future__ import annotations

import json
import sys
from typing import Any

PROTOCOL_VERSION = "2025-03-26"
SERVER_INFO = {"name": "issue-search-mcp-server", "version": "1.0.0"}

ISSUES: list[dict[str, Any]] = [
    {
        "issue_id": "ISS-101",
        "title": "Fix UTF-8 encoding in CSV export",
        "status": "in_review",
        "priority": "high",
        "assignee": "minh.tran",
        "labels": ["export", "csv", "backend"],
    },
    {
        "issue_id": "ISS-102",
        "title": "Add rate limit on /forgot-password endpoint",
        "status": "open",
        "priority": "critical",
        "assignee": "lan.nguyen",
        "labels": ["security", "auth"],
    },
    {
        "issue_id": "ISS-103",
        "title": "Optimize product search SQL index",
        "status": "done",
        "priority": "medium",
        "assignee": "minh.tran",
        "labels": ["performance", "database"],
    },
    {
        "issue_id": "ISS-104",
        "title": "CSV import skips duplicate emails without summary download",
        "status": "open",
        "priority": "high",
        "assignee": "an.pham",
        "labels": ["import", "csv", "validation"],
    },
]

TOOLS = [
    {
        "name": "search_issues",
        "description": "Search issues by keyword (in title/labels) with optional status filter and limit (1-20).",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["query"],
            "properties": {
                "query": {"type": "string", "minLength": 1, "description": "Search keyword (e.g. 'CSV', 'security')."},
                "status": {"type": "string", "enum": ["open", "in_review", "done"]},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
            },
        },
    },
    {
        "name": "get_issue",
        "description": "Fetch full details of a single issue by exact issue_id (e.g. ISS-101).",
        "inputSchema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["issue_id"],
            "properties": {
                "issue_id": {"type": "string", "description": "Exact issue ID such as ISS-101."},
            },
        },
    },
]

RESOURCES = [
    {
        "uri": "issues://schema",
        "name": "Issue Record Schema",
        "description": "Field definitions and allowed status/priority enums for the issue tracker.",
        "mimeType": "application/json",
    },
    {
        "uri": "issues://stats",
        "name": "Issue Tracker Summary Stats",
        "description": "Live count of issues grouped by status.",
        "mimeType": "application/json",
    },
]

PROMPTS = [
    {
        "name": "triage_issue",
        "description": "Reusable prompt template to triage an issue and propose priority + next step.",
        "arguments": [
            {"name": "issue_id", "description": "Issue ID to triage (e.g. ISS-102)", "required": True}
        ],
    }
]


def log_stderr(msg: str) -> None:
    print(f"[issue-mcp-server] {msg}", file=sys.stderr, flush=True)


def send_response(req_id: Any, result: dict[str, Any]) -> None:
    frame = {"jsonrpc": "2.0", "id": req_id, "result": result}
    sys.stdout.write(json.dumps(frame, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def send_error(req_id: Any, code: int, message: str) -> None:
    frame = {"jsonrpc": "2.0", "id": req_id, "error": {"code": code, "message": message}}
    sys.stdout.write(json.dumps(frame, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_tool_call(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "search_issues":
        query = args.get("query")
        status = args.get("status")
        limit = args.get("limit", 5)
        if not isinstance(query, str) or not query.strip():
            return {
                "isError": True,
                "content": [{"type": "text", "text": "Validation error: 'query' must be a non-empty string."}],
            }
        if not isinstance(limit, int) or not (1 <= limit <= 20):
            return {
                "isError": True,
                "content": [{"type": "text", "text": "Validation error: 'limit' must be an integer between 1 and 20."}],
            }
        if status is not None and status not in {"open", "in_review", "done"}:
            return {
                "isError": True,
                "content": [{"type": "text", "text": f"Validation error: invalid status {status!r}."}],
            }
        q = query.strip().lower()
        hits = [
            i for i in ISSUES
            if (q in i["title"].lower() or any(q in lb.lower() for lb in i["labels"]))
            and (status is None or i["status"] == status)
        ][:limit]
        return {
            "isError": False,
            "content": [{"type": "text", "text": json.dumps({"count": len(hits), "issues": hits}, ensure_ascii=False)}],
        }

    if name == "get_issue":
        issue_id = args.get("issue_id", "")
        match = next((i for i in ISSUES if i["issue_id"] == issue_id), None)
        if not match:
            return {
                "isError": True,
                "content": [{"type": "text", "text": f"Not found: issue '{issue_id}' does not exist."}],
            }
        return {
            "isError": False,
            "content": [{"type": "text", "text": json.dumps(match, ensure_ascii=False)}],
        }

    return {
        "isError": True,
        "content": [{"type": "text", "text": f"Unknown tool: '{name}'."}],
    }


def handle_resource_read(uri: str) -> dict[str, Any] | None:
    if uri == "issues://schema":
        schema_doc = {
            "fields": ["issue_id", "title", "status", "priority", "assignee", "labels"],
            "status_enum": ["open", "in_review", "done"],
            "priority_enum": ["critical", "high", "medium", "low"],
        }
        return {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(schema_doc)}]}
    if uri == "issues://stats":
        counts: dict[str, int] = {}
        for i in ISSUES:
            counts[i["status"]] = counts.get(i["status"], 0) + 1
        return {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(counts)}]}
    return None


def handle_prompt_get(name: str, args: dict[str, Any]) -> dict[str, Any] | None:
    if name != "triage_issue":
        return None
    issue_id = args.get("issue_id", "UNKNOWN")
    return {
        "description": "Triage workflow prompt for an issue",
        "messages": [
            {
                "role": "user",
                "content": {
                    "type": "text",
                    "text": (
                        f"Call `get_issue` for {issue_id}, check `issues://schema`, and summarize "
                        "priority, impact, and recommended next action in 3 concise bullet points."
                    ),
                },
            }
        ],
    }


def main() -> int:
    log_stderr("Started JSON-RPC 2.0 MCP server on stdio.")
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            send_error(None, -32700, f"Parse error: {exc}")
            continue

        req_id = req.get("id")
        method = req.get("method", "")
        params = req.get("params") or {}
        log_stderr(f"Received method={method} id={req_id}")

        if method == "initialize":
            send_response(
                req_id,
                {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                    "serverInfo": SERVER_INFO,
                },
            )
        elif method == "notifications/initialized":
            # Notification: no response required
            log_stderr("Client initialization complete.")
        elif method == "tools/list":
            send_response(req_id, {"tools": TOOLS})
        elif method == "tools/call":
            send_response(req_id, handle_tool_call(params.get("name", ""), params.get("arguments") or {}))
        elif method == "resources/list":
            send_response(req_id, {"resources": RESOURCES})
        elif method == "resources/read":
            res = handle_resource_read(params.get("uri", ""))
            if res is None:
                send_error(req_id, -32602, f"Unknown resource URI: {params.get('uri')!r}")
            else:
                send_response(req_id, res)
        elif method == "prompts/list":
            send_response(req_id, {"prompts": PROMPTS})
        elif method == "prompts/get":
            pr = handle_prompt_get(params.get("name", ""), params.get("arguments") or {})
            if pr is None:
                send_error(req_id, -32602, f"Unknown prompt: {params.get('name')!r}")
            else:
                send_response(req_id, pr)
        else:
            if req_id is not None:
                send_error(req_id, -32601, f"Method not found: {method}")

    log_stderr("stdin closed; shutting down.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
