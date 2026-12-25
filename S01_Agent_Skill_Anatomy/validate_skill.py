"""Validator for S01 (Agent Skill Anatomy).

Checks:
1. Skill directory contains SKILL.md with valid YAML frontmatter.
2. `name` follows [a-z0-9-]{1,64} and matches the skill directory name exactly.
3. `description` is non-empty, <= 1024 chars, and states what it does + when to use.
4. Progressive disclosure directories (`references/`, `scripts/`, `assets/`) exist and are populated.

Usage:
    python validate_skill.py code-review
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?$")


def parse_frontmatter(text: str) -> dict[str, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    if not m:
        return {}
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, val = line.split(":", 1)
            meta[key.strip()] = val.strip().strip('"').strip("'")
    return meta


def main() -> int:
    skill_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "code-review"
    skill_md = skill_dir / "SKILL.md"
    errors: list[str] = []

    if not skill_md.is_file():
        print(f"FAIL: {skill_md} not found.")
        return 1

    text = skill_md.read_text(encoding="utf-8")
    meta = parse_frontmatter(text)

    name = meta.get("name", "")
    desc = meta.get("description", "")

    if not name:
        errors.append("Missing 'name' in YAML frontmatter.")
    else:
        if not NAME_RE.match(name) or "--" in name:
            errors.append(f"Invalid skill name '{name}': must match lowercase a-z, 0-9, '-' (1-64 chars).")
        if name != skill_dir.name:
            errors.append(f"Skill name '{name}' does not match folder name '{skill_dir.name}'.")

    if not desc:
        errors.append("Missing 'description' in YAML frontmatter.")
    else:
        if len(desc) > 1024:
            errors.append(f"Description too long ({len(desc)} chars > 1024).")
        if "use when" not in desc.lower():
            errors.append("Description should explicitly state when to use the skill ('Use when...').")

    for sub in ("references", "scripts", "assets"):
        sub_path = skill_dir / sub
        if not sub_path.is_dir() or not any(sub_path.iterdir()):
            errors.append(f"Expected non-empty '{sub}/' directory inside {skill_dir.name}/.")

    if errors:
        print(f"[FAIL] {skill_dir.name}")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"[PASS] Skill '{name}' anatomy valid!")
    print(f"  - Folder matches name: {skill_dir.name} == {name}")
    print(f"  - Description length: {len(desc)} / 1024 chars")
    print("  - Subdirectories present: references/, scripts/, assets/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
