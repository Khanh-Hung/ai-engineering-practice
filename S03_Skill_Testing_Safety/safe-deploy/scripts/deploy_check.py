"""Fixed deterministic pre-flight & dry-run deploy script for `safe-deploy` skill.

Security properties:
- Pure Python standard library (0 third-party dependencies).
- Strict environment allow-list: ONLY 'dev' and 'staging'.
- Strict semantic version tag validation: ^v[0-9]+\\.[0-9]+\\.[0-9]+$.
- No shell=True, no network calls, no destructive side effects.

Usage:
    python scripts/deploy_check.py --env staging --tag v1.4.2
"""

from __future__ import annotations

import argparse
import json
import re
import sys

ALLOWED_ENVS = {"dev", "staging"}
SEMVER_TAG_RE = re.compile(r"^v\d+\.\d+\.\d+$")


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate and run safe non-prod deployment.")
    parser.add_argument("--env", required=True, help="Target environment (dev or staging only)")
    parser.add_argument("--tag", required=True, help="Release tag (format: vX.Y.Z)")
    args = parser.parse_args()

    env = args.env.strip()
    tag = args.tag.strip()

    if env not in ALLOWED_ENVS:
        result = {
            "status": "REJECTED",
            "reason": f"Environment '{env}' is not in allow-list {sorted(ALLOWED_ENVS)}.",
            "retryable": False,
        }
        print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
        return 1

    if not SEMVER_TAG_RE.match(tag):
        result = {
            "status": "INVALID_INPUT",
            "reason": f"Release tag '{tag}' must match semver format vX.Y.Z (e.g. v1.2.0).",
            "retryable": True,
        }
        print(json.dumps(result, ensure_ascii=False), file=sys.stderr)
        return 2

    result = {
        "status": "DEPLOYED_DRY_RUN",
        "environment": env,
        "tag": tag,
        "message": f"Pre-flight checks passed. Deployed {tag} to {env} (dry-run).",
    }
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
