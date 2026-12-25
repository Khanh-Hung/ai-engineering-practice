"""Measures exact Three-Tier Loading sizes & verifies SKILL.md stays under recommended size (S02).

Tiers:
- Tier 1 (Startup): YAML frontmatter (`name` + `description`) only.
- Tier 2 (On Activation): Full `SKILL.md` body (recommended < 500 lines & < 5000 tokens).
- Tier 3 (On Demand): Selective `references/`, `assets/`, and ONLY stdout/stderr of `scripts/`
  (script source code does NOT enter model context).

Usage:
    python measure_three_tier.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

BAILAM = Path(__file__).resolve().parent.parent
MAX_RECOMMENDED_LINES = 500
MAX_RECOMMENDED_TOKENS = 5000


def est_tokens(text: str) -> int:
    return max(1, round(len(text) / 4))


def parse_frontmatter(text: str) -> str:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    return m.group(1) if m else ""


def main() -> int:
    # 1. Measure three-tier loading for `code-review` skill
    cr = BAILAM / "S01_Agent_Skill_Anatomy" / "code-review"
    skill_text = (cr / "SKILL.md").read_text(encoding="utf-8")
    fm = parse_frontmatter(skill_text)
    body = skill_text[len(fm) :]

    # Run quick_scan.py to measure exact stdout size entering context (vs source size)
    script_path = cr / "scripts" / "quick_scan.py"
    sample_path = BAILAM / "S01_Agent_Skill_Anatomy" / "sample_pr.py"
    proc = subprocess.run(
        [sys.executable, str(script_path), str(sample_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    script_stdout = (proc.stdout + proc.stderr).strip()
    script_source = script_path.read_text(encoding="utf-8")

    sec_ref = (cr / "references" / "security-checklist.md").read_text(encoding="utf-8")
    mnt_ref = (cr / "references" / "maintainability-checklist.md").read_text(encoding="utf-8")
    tpl = (cr / "assets" / "review-report-template.md").read_text(encoding="utf-8")

    print("=== Three-Tier Loading Trace (`code-review` on `sample_pr.py`) ===")
    print(f"Tier 1 [Startup - Metadata only]:     {len(fm):5d} chars (~{est_tokens(fm):4d} tokens)")
    print(f"Tier 2 [Activation - SKILL.md]:       {len(skill_text):5d} chars (~{est_tokens(skill_text):4d} tokens, {len(skill_text.splitlines())} lines)")
    print(f"Tier 3 [On-demand - security ref]:    {len(sec_ref):5d} chars (~{est_tokens(sec_ref):4d} tokens)")
    print(f"Tier 3 [On-demand - maintain ref]:    {len(mnt_ref):5d} chars (~{est_tokens(mnt_ref):4d} tokens)")
    print(f"Tier 3 [On-demand - report template]: {len(tpl):5d} chars (~{est_tokens(tpl):4d} tokens)")
    print(
        f"Tier 3 [Script stdout ONLY]:          {len(script_stdout):5d} chars (~{est_tokens(script_stdout):4d} tokens) "
        f"[saved {len(script_source) - len(script_stdout)} chars by NOT loading script source ({len(script_source)} chars)]"
    )

    # 2. Check all SKILL.md files in repo against recommended size limit
    print("\n=== SKILL.md Size Audit Across All Skills (Target: < 500 lines, < 5000 tokens) ===")
    all_ok = True
    for skill_md in sorted(BAILAM.rglob("SKILL.md")):
        txt = skill_md.read_text(encoding="utf-8")
        lines = len(txt.splitlines())
        toks = est_tokens(txt)
        ok = lines < MAX_RECOMMENDED_LINES and toks < MAX_RECOMMENDED_TOKENS
        all_ok = all_ok and ok
        rel = skill_md.relative_to(BAILAM)
        print(f"[{'PASS' if ok else 'FAIL'}] {rel} -> {lines} lines, ~{toks} tokens")

    print(f"\nS02 Three-Tier & Size Gate: {'PASS' if all_ok else 'FAIL'}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
