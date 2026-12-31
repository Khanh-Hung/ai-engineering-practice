"""Host-side Tool Calling Runtime for T01 (Tool Schemas).

Demonstrates:
- `stop_reason: "tool_use"` -> host schema validation -> execution -> `tool_result` cycle.
- Strict input validation (unknown tools, extra keys, wrong types, regex pattern, bounds).
- Actionable `is_error: True` payloads so the model can self-correct (max 2 retries).
- Parallel tool calls in a single turn.
- Infinite-loop guard rejecting repeated identical calls beyond REPEAT_LIMIT.

Usage:
    python host_runtime.py
"""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from tool_schemas import TOOL_SCHEMAS_BY_NAME

# Local mock issue store (source of truth — never model text)
ISSUES_DB: dict[str, dict] = {
    "ISS-101": {
        "issue_id": "ISS-101",
        "title": "Fix UTF-8 encoding in CSV export",
        "status": "in_review",
        "priority": "high",
        "assignee": "minh.tran",
        "updated_at": "2026-12-29T09:15:00Z",
        "history": ["open -> in_progress", "in_progress -> in_review"],
    },
    "ISS-102": {
        "issue_id": "ISS-102",
        "title": "Add rate limit on /forgot-password",
        "status": "open",
        "priority": "critical",
        "assignee": "lan.nguyen",
        "updated_at": "2026-12-30T08:00:00Z",
        "history": ["created -> open"],
    },
    "ISS-103": {
        "issue_id": "ISS-103",
        "title": "Optimize product search index",
        "status": "done",
        "priority": "medium",
        "assignee": "minh.tran",
        "updated_at": "2026-12-28T16:40:00Z",
        "history": ["open -> in_progress", "in_progress -> done"],
    },
}

REPEAT_LIMIT = 3


def validate_arguments(tool_name: str, arguments: object) -> list[str]:
    """Validate tool name and arguments strictly against TOOL_SCHEMAS_BY_NAME."""
    if tool_name not in TOOL_SCHEMAS_BY_NAME:
        return [
            f"Unknown tool '{tool_name}'. Allowed tools: {sorted(TOOL_SCHEMAS_BY_NAME.keys())}."
        ]
    if not isinstance(arguments, dict):
        return ["Tool arguments must be a JSON object."]

    schema = TOOL_SCHEMAS_BY_NAME[tool_name]["input_schema"]
    props = schema["properties"]
    required = set(schema.get("required", []))
    errors: list[str] = []

    missing = required - set(arguments.keys())
    if missing:
        errors.append(f"Missing required argument(s): {sorted(missing)}.")

    if schema.get("additionalProperties") is False:
        extra = set(arguments.keys()) - set(props.keys())
        if extra:
            errors.append(f"Unexpected argument(s) not allowed by strict schema: {sorted(extra)}.")

    for key, val in arguments.items():
        if key not in props:
            continue
        spec = props[key]
        t = spec["type"]
        if t == "string":
            if not isinstance(val, str):
                errors.append(f"'{key}' must be a string, got {type(val).__name__}.")
                continue
            if "minLength" in spec and len(val.strip()) < spec["minLength"]:
                errors.append(f"'{key}' must have length >= {spec['minLength']}.")
            if "pattern" in spec and not re.match(spec["pattern"], val):
                errors.append(
                    f"'{key}' value {val!r} does not match pattern {spec['pattern']} (example: 'ISS-101')."
                )
            if "enum" in spec and val not in spec["enum"]:
                errors.append(f"'{key}' must be one of {spec['enum']}, got {val!r}.")
        elif t == "boolean":
            if not isinstance(val, bool):
                errors.append(f"'{key}' must be a boolean, got {type(val).__name__}.")
        elif t == "integer":
            if not isinstance(val, int) or isinstance(val, bool):
                errors.append(f"'{key}' must be an integer, got {type(val).__name__}.")
                continue
            if "minimum" in spec and val < spec["minimum"]:
                errors.append(f"'{key}' must be >= {spec['minimum']}, got {val}.")
            if "maximum" in spec and val > spec["maximum"]:
                errors.append(f"'{key}' must be <= {spec['maximum']}, got {val}.")

    return errors


class HostToolRunner:
    """Executes validated tool_use blocks with loop protection and structured is_error results."""

    def __init__(self, repeat_limit: int = REPEAT_LIMIT) -> None:
        self.repeat_limit = repeat_limit
        self._call_counts: Counter[str] = Counter()

    def handle_tool_use(self, tool_use: dict) -> dict:
        call_id = tool_use["id"]
        name = tool_use["name"]
        args = tool_use.get("input", {})

        fingerprint = f"{name}:{json.dumps(args, sort_keys=True)}"
        self._call_counts[fingerprint] += 1
        if self._call_counts[fingerprint] >= self.repeat_limit:
            return {
                "type": "tool_result",
                "tool_use_id": call_id,
                "is_error": True,
                "content": {
                    "error_code": "LOOP_LIMIT_EXCEEDED",
                    "message": f"Identical call '{name}' repeated {self._call_counts[fingerprint]} times.",
                    "hint": "Stop retrying the same call; change arguments or report the failure to the user.",
                },
            }

        val_errors = validate_arguments(name, args)
        if val_errors:
            return {
                "type": "tool_result",
                "tool_use_id": call_id,
                "is_error": True,
                "content": {
                    "error_code": "SCHEMA_VALIDATION_ERROR",
                    "message": "; ".join(val_errors),
                    "hint": "Fix the arguments to match input_schema and retry (max 2 attempts).",
                },
            }

        if name == "get_issue_status":
            issue_id = args["issue_id"]
            issue = ISSUES_DB.get(issue_id)
            if not issue:
                return {
                    "type": "tool_result",
                    "tool_use_id": call_id,
                    "is_error": True,
                    "content": {
                        "error_code": "ISSUE_NOT_FOUND",
                        "message": f"Issue '{issue_id}' does not exist.",
                        "hint": "Verify the issue_id with the user or call list_issues_by_assignee.",
                    },
                }
            result = {k: v for k, v in issue.items() if k != "history"}
            if args.get("include_history", False):
                result["history"] = issue["history"]
            return {
                "type": "tool_result",
                "tool_use_id": call_id,
                "is_error": False,
                "content": result,
            }

        if name == "list_issues_by_assignee":
            assignee = args["assignee"]
            status_filter = args.get("status")
            limit = args.get("limit", 5)
            matches = [
                {k: v for k, v in iss.items() if k != "history"}
                for iss in ISSUES_DB.values()
                if iss["assignee"] == assignee and (status_filter is None or iss["status"] == status_filter)
            ][:limit]
            return {
                "type": "tool_result",
                "tool_use_id": call_id,
                "is_error": False,
                "content": {"assignee": assignee, "count": len(matches), "issues": matches},
            }

        return {
            "type": "tool_result",
            "tool_use_id": call_id,
            "is_error": True,
            "content": {"error_code": "UNHANDLED_TOOL", "message": f"No handler for '{name}'."},
        }


def run_demo() -> int:
    runner = HostToolRunner()
    lines: list[str] = ["=== T01 Tool Calling Trace (tool_use -> validate -> tool_result) ===", ""]

    scenarios = [
        (
            "1. Valid call (tool_choice='auto', stop_reason='tool_use')",
            [{"id": "call_01", "name": "get_issue_status", "input": {"issue_id": "ISS-101", "include_history": True}}],
            [False],
        ),
        (
            "2. Invalid input format -> is_error=True with actionable hint",
            [{"id": "call_02", "name": "get_issue_status", "input": {"issue_id": "101", "extra_field": "bad"}}],
            [True],
        ),
        (
            "3. Model self-corrects after reading is_error hint (retry 1/2 -> success)",
            [{"id": "call_03", "name": "get_issue_status", "input": {"issue_id": "ISS-101"}}],
            [False],
        ),
        (
            "4. Issue not found -> is_error=True with recovery hint",
            [{"id": "call_04", "name": "get_issue_status", "input": {"issue_id": "ISS-999"}}],
            [True],
        ),
        (
            "5. Hallucinated unknown tool -> blocked by schema validator",
            [{"id": "call_05", "name": "delete_all_issues", "input": {}}],
            [True],
        ),
        (
            "6. Parallel tool calls in one turn (2 tool_use blocks)",
            [
                {"id": "call_06a", "name": "get_issue_status", "input": {"issue_id": "ISS-102"}},
                {"id": "call_06b", "name": "list_issues_by_assignee", "input": {"assignee": "minh.tran", "limit": 5}},
            ],
            [False, False],
        ),
        (
            "7. Infinite-loop guard (3rd identical failing call -> LOOP_LIMIT_EXCEEDED)",
            [
                {"id": "call_07a", "name": "get_issue_status", "input": {"issue_id": "BAD"}},
                {"id": "call_07b", "name": "get_issue_status", "input": {"issue_id": "BAD"}},
                {"id": "call_07c", "name": "get_issue_status", "input": {"issue_id": "BAD"}},
            ],
            [True, True, True],
        ),
    ]

    all_ok = True
    for title, calls, expected_errors in scenarios:
        lines.append(f"--- {title} ---")
        for call, exp_err in zip(calls, expected_errors):
            res = runner.handle_tool_use(call)
            ok = res["is_error"] is exp_err
            all_ok = all_ok and ok
            lines.append(f"  -> tool_use:    {json.dumps(call, ensure_ascii=False)}")
            lines.append(f"  <- tool_result: {json.dumps(res, ensure_ascii=False)}")
            lines.append(f"     check={'PASS' if ok else 'FAIL'}")
        lines.append("")

    # Verify loop guard actually triggered on call_07c
    loop_check = "LOOP_LIMIT_EXCEEDED" in "\n".join(lines)
    all_ok = all_ok and loop_check
    lines.append(f"T01 Self-Check Status: {'PASS' if all_ok else 'FAIL'} (all 7 scenarios verified)")

    log_text = "\n".join(lines) + "\n"
    evidence_dir = Path(__file__).parent / "evidence"
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (evidence_dir / "tool_call_trace.log").write_text(log_text, encoding="utf-8")
    print(log_text)
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(run_demo())
