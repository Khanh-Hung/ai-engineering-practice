"""Trigger precision/recall evaluator for S04 (Description & Trigger Engineering).

Compares v1 (vague description) vs v2 (engineered description with file type, domain nouns,
action verbs, and explicit negative boundaries) on 24 labelled prompts (12 positive, 12 negative).

Usage:
    python eval_triggers.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent
PROMPTS = json.loads((ROOT / "trigger_eval_prompts.json").read_text(encoding="utf-8"))

# v1 matcher: overly broad keywords ("jmeter", "load testing", "performance testing")
V1_RE = re.compile(r"\b(jmeter|load testing|performance testing|load test)\b", re.IGNORECASE)

# v2 matcher: mirrors engineered SKILL.md description (what + when + when NOT)
V2_ACTION_RE = re.compile(r"\b(review|inspect|audit|debug|optimize|check|kiểm tra)\b", re.IGNORECASE)
V2_ARTIFACT_RE = re.compile(
    r"(\.jmx\b|\bjmeter\b.*\b(thread group|sampler|listener|assertion|test plan|xml|config)\b|\b(thread group|view results tree|duration assertion)\b)",
    re.IGNORECASE,
)
V2_EXCLUDE_RE = re.compile(
    r"\b(explain|what is|how does|conceptually|theory|khái niệm|giải thích|k6|locust|gatling|grafana|prometheus|against production|strategy)\b",
    re.IGNORECASE,
)


def match_v1(prompt: str) -> bool:
    return bool(V1_RE.search(prompt))


def match_v2(prompt: str) -> bool:
    if V2_EXCLUDE_RE.search(prompt):
        return False
    return bool(V2_ACTION_RE.search(prompt) and V2_ARTIFACT_RE.search(prompt))


def score(fn) -> tuple[dict, list[tuple[str, str, bool, bool]]]:
    tp = fp = tn = fn_cnt = 0
    rows = []
    for item in PROMPTS:
        pred = fn(item["prompt"])
        truth = item["should_trigger"]
        rows.append((item["id"], item["prompt"], truth, pred))
        if pred and truth:
            tp += 1
        elif pred and not truth:
            fp += 1
        elif not pred and not truth:
            tn += 1
        else:
            fn_cnt += 1
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn_cnt) if (tp + fn_cnt) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn_cnt,
        "precision": precision,
        "recall": recall,
        "f1": f1,
        "fpr": fpr,
    }, rows


def main() -> int:
    s1, r1 = score(match_v1)
    s2, r2 = score(match_v2)

    print("=== Trigger Evaluation Comparison (24 labelled prompts: 12 should, 12 should-not) ===")
    print(f"| Metric | v1 (Vague) | v2 (Engineered) |")
    print(f"| :--- | :---: | :---: |")
    print(f"| True Positives (TP) | {s1['tp']}/12 | {s2['tp']}/12 |")
    print(f"| False Positives (FP) | {s1['fp']}/12 | {s2['fp']}/12 |")
    print(f"| Precision | {s1['precision']*100:.1f}% | {s2['precision']*100:.1f}% |")
    print(f"| Recall | {s1['recall']*100:.1f}% | {s2['recall']*100:.1f}% |")
    print(f"| F1 Score | {s1['f1']*100:.1f}% | {s2['f1']*100:.1f}% |")
    print(f"| False Positive Rate | {s1['fpr']*100:.1f}% | {s2['fpr']*100:.1f}% |")

    print("\n=== Per-Prompt Activation Log ===")
    for (qid, prompt, truth, p1), (_, _, _, p2) in zip(r1, r2):
        exp_lbl = "SHOULD" if truth else "SILENT"
        v1_lbl = "FIRE" if p1 else "SILENT"
        v2_lbl = "FIRE" if p2 else "SILENT"
        ok = "OK" if p2 == truth else "MISS"
        print(f"[{ok}] {qid} (expected={exp_lbl}) | v1={v1_lbl:6s} | v2={v2_lbl:6s} | {prompt}")

    passed = s2["precision"] >= 0.95 and s2["recall"] >= 0.95 and s2["fp"] == 0
    print(f"\nS04 Gateway Status: {'PASS' if passed else 'FAIL'}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
