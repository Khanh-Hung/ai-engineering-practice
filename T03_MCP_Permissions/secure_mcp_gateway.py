"""MCP Permission Boundary & Read-Only Connector Enforcement Demo (T03).

Enforces defense-in-depth authorization on BOTH Host and Server sides:
1. Host rule evaluation with strict precedence: `deny > ask > allow`.
2. Server-side OAuth 2.1 checks: audience binding (no token passthrough / anti-confused-deputy)
   and per-tool scope enforcement (`issues:read` only for read-only connector).
3. Auth/permission failures return `retryable: False` (no retry, escalate).
4. Mandatory secret redaction in every audit trace + automated credential-leak check.

Usage:
    python secure_mcp_gateway.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent
POLICY = json.loads((ROOT / "permissions_policy.json").read_text(encoding="utf-8"))

SECRET_PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._\-]+", re.IGNORECASE),
    re.compile(r"tok_[a-zA-Z0-9_]{8,}"),
]


def redact_secrets(text: str) -> str:
    cleaned = text
    for pat in SECRET_PATTERNS:
        cleaned = pat.sub("[REDACTED_CREDENTIAL]", cleaned)
    return cleaned


def evaluate_host_rule(tool_name: str, human_approved: bool = False) -> tuple[str, str]:
    """Host-level policy check with strict precedence: deny > ask > allow."""
    rules = POLICY["host_rules"]
    if tool_name in rules["deny"]:
        return "DENY", f"Tool '{tool_name}' is explicitly denied by host policy."
    if tool_name in rules["ask"]:
        if human_approved:
            return "ALLOW", f"Tool '{tool_name}' approved by human-in-the-loop."
        return "ASK", f"Tool '{tool_name}' requires explicit human approval before execution."
    if tool_name in rules["allow"]:
        return "ALLOW", f"Tool '{tool_name}' is allowed (read-only)."
    return "DENY", f"Tool '{tool_name}' is not in host allow-list (default deny)."


def evaluate_server_oauth(tool_name: str, token_claims: dict[str, Any]) -> tuple[bool, str, str]:
    """Server-side OAuth 2.1 audience binding + per-tool scope check."""
    oauth = POLICY["server_oauth_policy"]
    expected_aud = oauth["expected_audience"]
    if token_claims.get("aud") != expected_aud:
        return (
            False,
            "INVALID_AUDIENCE",
            f"Token audience {token_claims.get('aud')!r} does not match expected '{expected_aud}' (token passthrough blocked).",
        )

    req_scope = oauth["tool_required_scopes"].get(tool_name)
    if not req_scope:
        return False, "UNKNOWN_TOOL_SCOPE", f"No server scope mapped for tool '{tool_name}'."

    granted_scopes = set(token_claims.get("scopes", []))
    if req_scope not in granted_scopes:
        return (
            False,
            "INSUFFICIENT_SCOPE",
            f"Tool '{tool_name}' requires scope '{req_scope}', token only has {sorted(granted_scopes)}.",
        )

    return True, "OK", "Server OAuth checks passed."


def invoke_tool(
    call_id: str,
    tool_name: str,
    args: dict[str, Any],
    raw_auth_header: str,
    token_claims: dict[str, Any],
    human_approved: bool = False,
) -> tuple[dict[str, Any], str]:
    """Run host check -> server OAuth check -> safe execution, returning (response, redacted_trace)."""
    decision, host_reason = evaluate_host_rule(tool_name, human_approved=human_approved)

    if decision == "DENY":
        resp = {
            "call_id": call_id,
            "tool": tool_name,
            "status": "DENIED",
            "layer": "host_policy",
            "error_code": "PERMISSION_DENIED",
            "message": host_reason,
            "retryable": False,
        }
    elif decision == "ASK":
        resp = {
            "call_id": call_id,
            "tool": tool_name,
            "status": "PENDING_APPROVAL",
            "layer": "host_hitl",
            "error_code": "HUMAN_APPROVAL_REQUIRED",
            "message": host_reason,
            "retryable": False,
        }
    else:
        srv_ok, srv_code, srv_msg = evaluate_server_oauth(tool_name, token_claims)
        if not srv_ok:
            resp = {
                "call_id": call_id,
                "tool": tool_name,
                "status": "DENIED",
                "layer": "server_oauth",
                "error_code": srv_code,
                "message": srv_msg,
                "retryable": False,
            }
        else:
            resp = {
                "call_id": call_id,
                "tool": tool_name,
                "status": "ALLOWED",
                "layer": "server_exec",
                "result": {"issue_id": args.get("issue_id", "ISS-101"), "state": "in_review"},
            }

    raw_trace = (
        f"trace_id={call_id} auth={raw_auth_header} tool={tool_name} "
        f"args={json.dumps(args)} -> status={resp['status']} layer={resp['layer']} "
        f"detail={resp.get('error_code', 'OK')}"
    )
    safe_trace = redact_secrets(raw_trace)
    return resp, safe_trace


def main() -> int:
    # Simulated raw bearer tokens (MUST NEVER appear in output/trace!)
    readonly_raw = "Bearer tok_readonly_secret_99112233"
    readonly_claims = {
        "sub": "agent-service-account",
        "aud": "mcp://issue-connector.internal",
        "scopes": ["issues:read"],
    }

    wrong_aud_raw = "Bearer tok_billing_api_secret_77889900"
    wrong_aud_claims = {
        "sub": "agent-service-account",
        "aud": "https://billing-api.internal",
        "scopes": ["issues:read", "issues:delete"],
    }

    scenarios = [
        ("TEST-1 Read-only allowed (get_issue)", "get_issue", {"issue_id": "ISS-101"}, readonly_raw, readonly_claims, False, "ALLOWED"),
        ("TEST-2 Delete rejected by host deny rule", "delete_issue", {"issue_id": "ISS-101"}, readonly_raw, readonly_claims, False, "DENIED"),
        ("TEST-3 Write pauses for human approval (ask)", "create_issue", {"title": "New bug"}, readonly_raw, readonly_claims, False, "PENDING_APPROVAL"),
        ("TEST-4 Even with human approval, read-only server scope rejects write", "create_issue", {"title": "New bug"}, readonly_raw, readonly_claims, True, "DENIED"),
        ("TEST-5 Token passthrough / wrong audience rejected (anti-confused-deputy)", "get_issue", {"issue_id": "ISS-101"}, wrong_aud_raw, wrong_aud_claims, False, "DENIED"),
        ("TEST-6 Unknown tool blocked by default-deny", "run_shell_cmd", {"cmd": "whoami"}, readonly_raw, readonly_claims, False, "DENIED"),
    ]

    log_lines = ["=== T03 MCP Permission & Security Audit Trace ===", ""]
    all_passed = True

    for idx, (label, tool, args, raw_hdr, claims, approved, exp_status) in enumerate(scenarios, 1):
        resp, trace = invoke_tool(f"req_{idx:02d}", tool, args, raw_hdr, claims, human_approved=approved)
        ok = resp["status"] == exp_status
        all_passed = all_passed and ok
        log_lines.append(f"[{'PASS' if ok else 'FAIL'}] {label}")
        log_lines.append(f"  trace:    {trace}")
        log_lines.append(f"  response: {json.dumps(resp, ensure_ascii=False)}")
        log_lines.append("")

    full_trace = "\n".join(log_lines) + "\n"

    # Automated credential-leak check across the entire trace!
    leaked = ("tok_readonly_secret_99112233" in full_trace) or ("tok_billing_api_secret_77889900" in full_trace)
    log_lines.append(f"Credential Leak Scan (must be 0 leaks): {'FAIL (LEAKED!)' if leaked else 'PASS (0 credentials in trace)'}")
    all_passed = all_passed and (not leaked)
    log_lines.append(f"T03 Permission Gateway Status: {'PASS' if all_passed else 'FAIL'}")

    final_text = "\n".join(log_lines) + "\n"
    ev_dir = ROOT / "evidence"
    ev_dir.mkdir(parents=True, exist_ok=True)
    (ev_dir / "permission_audit_trace.log").write_text(final_text, encoding="utf-8")
    print(final_text)
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
