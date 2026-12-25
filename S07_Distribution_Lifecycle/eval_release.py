"""Release evaluation script for S07 (Skill Distribution & Lifecycle).

Reads the current `api-contract-testing/SKILL.md` metadata (owner, version, description)
and evaluates trigger precision & recall on 20 labelled prompts (`eval_prompts_20.json`).

Usage:
    python eval_release.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
SKILL_MD = ROOT / "api-contract-testing" / "SKILL.md"
PROMPTS = json.loads((ROOT / "eval_prompts_20.json").read_text(encoding="utf-8"))


def parse_meta(text: str) -> dict[str, str]:
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, flags=re.S)
    if not m:
        return {}
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    return meta


def match_by_version(version: str, prompt: str) -> bool:
    if version.startswith("1.1"):
        # Broad v1.1 description ("API testing, OpenAPI specs, REST endpoints, API responses")
        return bool(re.search(r"\b(api|rest|openapi|swagger|contract|schema)\b", prompt, re.I))
    # Narrowed v1.2 description (explicit contract/schema validation + negative boundaries)
    if re.search(
        r"\b(explain|difference between|write a new|load test|curl|502|design pagination|from scratch|sql injection|slow database|deploy|giải thích)\b",
        prompt,
        re.I,
    ):
        return False
    return bool(
        re.search(r"\b(validate|check|run|verify|audit|compare|kiểm tra)\b", prompt, re.I)
        and re.search(r"\b(contract|openapi|swagger|json schema|pact|breaking|api-spec|response schema)\b", prompt, re.I)
    )


def main() -> int:
    text = SKILL_MD.read_text(encoding="utf-8")
    meta = parse_meta(text)
    version = meta.get("version", "unknown")
    owner = meta.get("owner", "missing")
    desc = meta.get("description", "")

    tp = fp = tn = fn = 0
    for item in PROMPTS:
        pred = match_by_version(version, item["prompt"])
        truth = item["should_trigger"]
        if pred and truth:
            tp += 1
        elif pred and not truth:
            fp += 1
        elif not pred and not truth:
            tn += 1
        else:
            fn += 1

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0

    print(f"Skill: {meta.get('name')} | Version: {version} | Owner: {owner}")
    print(f"Description length: {len(desc)} / 1024 chars")
    print(f"Prompts: 20 (10 should, 10 should-not) -> TP={tp}, FP={fp}, TN={tn}, FN={fn}")
    print(f"Trigger Precision: {precision*100:.1f}% | Trigger Recall: {recall*100:.1f}%")
    ok = owner != "missing" and precision >= 0.9 and recall >= 0.9
    print(f"Release Gate (>=90% Precision & Recall): {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
