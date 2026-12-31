"""Strict tool schema definitions for T01 (Tool Schemas — Issue Status Lookup).

Design principles:
- Clear tool name, concise description, and typed input_schema with `additionalProperties: false`.
- `strict: True` to enforce exact contract where the platform supports strict schema mode.
- Pagination (`limit`) on list tools to prevent context overflow.
"""

from __future__ import annotations

TOOL_DEFINITIONS: list[dict] = [
    {
        "name": "get_issue_status",
        "description": (
            "Look up the current workflow status, priority, assignee, and last updated timestamp "
            "of a single issue by its exact issue_id (format: ISS-101). Use this when the user "
            "asks about the state of a specific ticket."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["issue_id"],
            "properties": {
                "issue_id": {
                    "type": "string",
                    "pattern": r"^ISS-\d{3,4}$",
                    "description": "Exact issue identifier matching ISS- followed by 3-4 digits (e.g. ISS-101).",
                },
                "include_history": {
                    "type": "boolean",
                    "default": False,
                    "description": "Set true to include the last 3 status transitions.",
                },
            },
        },
    },
    {
        "name": "list_issues_by_assignee",
        "description": (
            "List issues assigned to a specific engineer, optionally filtered by status. "
            "Returns up to `limit` items (1-20) to keep responses compact."
        ),
        "strict": True,
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["assignee"],
            "properties": {
                "assignee": {
                    "type": "string",
                    "minLength": 2,
                    "description": "Username of the assignee (e.g. 'minh.tran').",
                },
                "status": {
                    "type": "string",
                    "enum": ["open", "in_progress", "in_review", "done"],
                    "description": "Optional status filter.",
                },
                "limit": {
                    "type": "integer",
                    "minimum": 1,
                    "maximum": 20,
                    "default": 5,
                    "description": "Maximum number of issues to return (1-20).",
                },
            },
        },
    },
]

TOOL_SCHEMAS_BY_NAME: dict[str, dict] = {t["name"]: t for t in TOOL_DEFINITIONS}
