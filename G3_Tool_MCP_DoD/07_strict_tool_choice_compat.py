"""Mục 7 (PE 11, Claude docs): Compatible `tool_choice` with strict tool use.

Some models (e.g. Claude Opus 5.5 / Sonnet 5.5 with strict tool use or extended thinking)
reject forced tool choice (`any` or named `tool`) and require `tool_choice: {"type": "auto"}`
or `{"type": "none"}`.

This helper enforces model compatibility automatically so API requests do not fail with HTTP 400.

Usage:
    python 07_strict_tool_choice_compat.py
"""

from __future__ import annotations

MODELS_REJECTING_FORCED_TOOL_CHOICE = {
    "claude-opus-5-5",
    "claude-sonnet-5-5",
}


def build_tool_choice_payload(
    model: str,
    strict_tools: bool,
    requested_choice: dict,
) -> tuple[dict, str]:
    """Return a model-compatible tool_choice dict and a diagnostic note."""
    choice_type = requested_choice.get("type", "auto")
    is_forced = choice_type in {"any", "tool"}

    if model in MODELS_REJECTING_FORCED_TOOL_CHOICE and strict_tools and is_forced:
        return (
            {"type": "auto"},
            f"Downgraded forced tool_choice '{choice_type}' -> 'auto' for {model} with strict=True.",
        )

    return requested_choice, f"Kept requested tool_choice '{choice_type}' for {model}."


def main() -> int:
    tests = [
        ("Opus 5.5 + strict + forced 'any' -> downgraded to 'auto'", "claude-opus-5-5", True, {"type": "any"}, {"type": "auto"}),
        ("Sonnet 5.5 + strict + forced named 'tool' -> downgraded to 'auto'", "claude-sonnet-5-5", True, {"type": "tool", "name": "get_issue_status"}, {"type": "auto"}),
        ("Sonnet 5.5 + strict + 'none' -> kept 'none'", "claude-sonnet-5-5", True, {"type": "none"}, {"type": "none"}),
        ("Opus 5.5 + strict + 'auto' -> kept 'auto'", "claude-opus-5-5", True, {"type": "auto"}, {"type": "auto"}),
        ("Legacy model + forced named 'tool' -> kept named 'tool'", "claude-sonnet-4-5", True, {"type": "tool", "name": "get_issue_status"}, {"type": "tool", "name": "get_issue_status"}),
    ]

    all_ok = True
    for label, model, strict, req, exp in tests:
        actual, note = build_tool_choice_payload(model, strict, req)
        ok = actual == exp
        all_ok = all_ok and ok
        print(f"[{'PASS' if ok else 'FAIL'}] {label} -> {actual} ({note})")

    print(f"\nItem 7 Check: {'PASS' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
