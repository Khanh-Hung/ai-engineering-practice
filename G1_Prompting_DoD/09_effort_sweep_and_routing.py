"""Mục 9 (PE 07, PE 08): Reasoning-depth effort sweep per route & selective `<thinking>` trace.

Demonstrates choosing the minimum reasoning effort that hits quality target per route,
and enabling `<thinking>` / `<answer>` tags ONLY where an auditable trace is required.

Usage:
    python 09_effort_sweep_and_routing.py
"""

from __future__ import annotations

import re

EFFORT_SWEEP = {
    "route_a_simple_triage": {
        "target_accuracy": 0.95,
        "audit_trace_required": False,
        "runs": [
            {"effort": "none", "accuracy": 0.96, "p95_ms": 420, "cost_per_1k_usd": 0.45},
            {"effort": "low", "accuracy": 0.97, "p95_ms": 810, "cost_per_1k_usd": 0.95},
            {"effort": "medium", "accuracy": 0.97, "p95_ms": 1850, "cost_per_1k_usd": 2.40},
            {"effort": "high", "accuracy": 0.98, "p95_ms": 4200, "cost_per_1k_usd": 5.80},
        ],
    },
    "route_b_billing_sla_audit": {
        "target_accuracy": 0.95,
        "audit_trace_required": True,
        "runs": [
            {"effort": "none", "accuracy": 0.72, "p95_ms": 480, "cost_per_1k_usd": 0.50},
            {"effort": "low", "accuracy": 0.86, "p95_ms": 950, "cost_per_1k_usd": 1.10},
            {"effort": "medium", "accuracy": 0.96, "p95_ms": 2100, "cost_per_1k_usd": 2.60},
            {"effort": "high", "accuracy": 0.97, "p95_ms": 5100, "cost_per_1k_usd": 6.40},
        ],
    },
}

SAMPLE_AUDITABLE_OUTPUT = """<thinking>
1. Email SLA states 30s; Slack note proposes 5 minutes due to rate limits.
2. Product Owner has not signed off on Slack exception -> conflict unresolved.
</thinking>
<answer>{"status": "needs_clarification", "unresolved_channel": "Slack"}</answer>"""


def pick_optimal_effort(route_cfg: dict) -> dict:
    passing = [r for r in route_cfg["runs"] if r["accuracy"] >= route_cfg["target_accuracy"]]
    return min(passing, key=lambda r: r["cost_per_1k_usd"])


def main() -> int:
    print("=== Effort Sweep Decision per Route ===")
    for route_name, cfg in EFFORT_SWEEP.items():
        best = pick_optimal_effort(cfg)
        trace_mode = "<thinking>/<answer> enabled (auditable)" if cfg["audit_trace_required"] else "direct output (no <thinking> overhead)"
        print(
            f"- {route_name}: selected effort='{best['effort']}' "
            f"(acc={best['accuracy']*100:.0f}%, p95={best['p95_ms']}ms, cost=${best['cost_per_1k_usd']:.2f}/1k) "
            f"| trace: {trace_mode}"
        )

    has_thinking = bool(re.search(r"<thinking>.*?</thinking>", SAMPLE_AUDITABLE_OUTPUT, re.S))
    has_answer = bool(re.search(r"<answer>.*?</answer>", SAMPLE_AUDITABLE_OUTPUT, re.S))
    print(f"\nAuditable tag check (<thinking> & <answer> present on Route B): {has_thinking and has_answer}")
    ok = has_thinking and has_answer
    print(f"Item 9 Check: {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
