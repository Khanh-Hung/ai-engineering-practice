"""Fixed deterministic form-filling script for `form-filler` skill.

Low-freedom execution:
- Pure Python stdlib (0 external dependencies, 0 network calls).
- Validates all required fields and semver format before writing.
- Restricts output strictly inside `./output/` (blocks path traversal `../`).
- Emits actionable errors to stderr (exit 2 = fixable input error, exit 1 = security block).

Usage:
    python scripts/fill_form.py --data sample_input.json --out release_v1.2.0.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

REQUIRED_FIELDS = ("requester", "service_name", "version", "environment", "change_summary")
ALLOWED_ENVS = {"dev", "staging"}
SEMVER_RE = re.compile(r"^v\d+\.\d+\.\d+$")


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministically fill release approval form.")
    parser.add_argument("--data", required=True, help="Path to JSON file with form fields")
    parser.add_argument("--out", required=True, help="Output filename (placed inside ./output/)")
    args = parser.parse_args()

    skill_root = Path(__file__).resolve().parent.parent
    template_path = skill_root / "assets" / "release-approval-form.md"
    safe_out_dir = (skill_root / "output").resolve()
    safe_out_dir.mkdir(parents=True, exist_ok=True)

    # Block path traversal: target must stay strictly inside safe_out_dir
    out_candidate = (safe_out_dir / args.out).resolve()
    try:
        out_candidate.relative_to(safe_out_dir)
    except ValueError:
        print(
            f"SECURITY_BLOCK: Output path '{args.out}' escapes allowed directory '{safe_out_dir}'.",
            file=sys.stderr,
        )
        return 1

    data_path = Path(args.data)
    if not data_path.is_file():
        print(f"INPUT_ERROR: Data file not found: {data_path}", file=sys.stderr)
        return 2

    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(f"INPUT_ERROR: Invalid JSON in {data_path}: {exc}", file=sys.stderr)
        return 2

    missing = [f for f in REQUIRED_FIELDS if not isinstance(data.get(f), str) or not data[f].strip()]
    if missing:
        print(f"INPUT_ERROR: Missing or empty required fields: {missing}", file=sys.stderr)
        return 2

    if not SEMVER_RE.match(data["version"].strip()):
        print(f"INPUT_ERROR: 'version' must match vX.Y.Z, got {data['version']!r}", file=sys.stderr)
        return 2

    if data["environment"].strip() not in ALLOWED_ENVS:
        print(
            f"SECURITY_BLOCK: Environment {data['environment']!r} not in allowed list {sorted(ALLOWED_ENVS)}.",
            file=sys.stderr,
        )
        return 1

    rendered = template_path.read_text(encoding="utf-8")
    for field in REQUIRED_FIELDS:
        rendered = rendered.replace("{{" + field + "}}", data[field].strip())

    out_candidate.write_text(rendered, encoding="utf-8")
    print(f"OK: Filled form written to {out_candidate.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
