"""Deterministic static quick-scan helper for the `code-review` skill.

Scans a source file or directory for high-signal patterns before manual LLM review:
- Hardcoded secrets (API keys, passwords, tokens)
- Raw SQL string interpolation / shell=True / eval()
- Bare except blocks and leftover debug prints / TODOs

Usage:
    python scripts/quick_scan.py <file_or_directory>
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

RULES: list[tuple[str, str, re.Pattern[str]]] = [
    (
        "CRITICAL",
        "Potential hardcoded secret",
        re.compile(r"(api_key|secret|password|token)\s*=\s*['\"][^'\"]{6,}['\"]", re.IGNORECASE),
    ),
    (
        "CRITICAL",
        "Potential SQL injection via string formatting",
        re.compile(r"(SELECT|INSERT|UPDATE|DELETE)\b.*(\{|\+\s*[a-zA-Z_]|%s)", re.IGNORECASE),
    ),
    (
        "CRITICAL",
        "Unsafe dynamic execution (eval/exec/shell=True)",
        re.compile(r"\b(eval|exec)\s*\(|shell\s*=\s*True"),
    ),
    (
        "MAJOR",
        "Bare except clause swallowing errors",
        re.compile(r"^\s*except\s*:\s*$"),
    ),
    (
        "MINOR",
        "Leftover debug print / console.log",
        re.compile(r"\b(print\s*\(|console\.log\s*\()"),
    ),
    (
        "MINOR",
        "Unresolved TODO/FIXME marker",
        re.compile(r"\b(TODO|FIXME)\b"),
    ),
]

SUPPORTED_EXTS = {".py", ".js", ".ts", ".tsx", ".go", ".java"}


def scan_file(path: Path) -> list[str]:
    findings: list[str] = []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError as exc:
        return [f"[ERROR] Cannot read {path}: {exc}"]

    for lineno, line in enumerate(lines, start=1):
        for severity, desc, pattern in RULES:
            if pattern.search(line):
                findings.append(f"[{severity}] {path.name}:{lineno} — {desc}: {line.strip()}")
    return findings


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/quick_scan.py <file_or_directory>", file=sys.stderr)
        return 2

    target = Path(sys.argv[1])
    if not target.exists():
        print(f"Error: path not found: {target}", file=sys.stderr)
        return 1

    files = [target] if target.is_file() else [
        p for p in target.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
    ]

    all_findings: list[str] = []
    for f in files:
        all_findings.extend(scan_file(f))

    if not all_findings:
        print(f"Quick scan clean ({len(files)} file(s) scanned, 0 findings).")
        return 0

    print(f"Quick scan completed ({len(files)} file(s) scanned, {len(all_findings)} finding(s)):")
    for item in all_findings:
        print(f"  - {item}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
