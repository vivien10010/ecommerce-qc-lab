#!/usr/bin/env python3
"""Run deterministic offline QC benchmark cases."""
from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any

SCRIPT = Path(__file__).with_name("qc_check.py")
spec = importlib.util.spec_from_file_location("qc_check", SCRIPT)
assert spec and spec.loader
qc_check = importlib.util.module_from_spec(spec)
sys.modules["qc_check"] = qc_check
spec.loader.exec_module(qc_check)


def code_set(report: dict[str, Any]) -> set[str]:
    return {issue["code"] for issue in report.get("issues", [])}


def evaluate(case: dict[str, Any]) -> dict[str, Any]:
    report = qc_check.run_review(case["knowledge"], case["bundle"])
    predicted = code_set(report)
    expected = set(case.get("expected_codes", []))
    true_positive = predicted & expected
    false_positive = predicted - expected
    false_negative = expected - predicted
    classification = "exact" if predicted == expected else ("partial" if true_positive else "missed")
    return {
        "case_id": case.get("id", "unknown"),
        "classification": classification,
        "expected_codes": sorted(expected),
        "predicted_codes": sorted(predicted),
        "true_positive": sorted(true_positive),
        "false_positive": sorted(false_positive),
        "false_negative": sorted(false_negative),
        "overall_status": report["overall_status"],
        "quality_score": report["quality_score"],
        "next_action": report["next_action"],
        "report": report,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("cases", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    results = []
    for line_number, line in enumerate(args.cases.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            case = json.loads(line)
        except json.JSONDecodeError as exc:
            raise SystemExit(f"Invalid JSON on line {line_number}: {exc}")
        results.append(evaluate(case))

    tp = sum(len(result["true_positive"]) for result in results)
    fp = sum(len(result["false_positive"]) for result in results)
    fn = sum(len(result["false_negative"]) for result in results)
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 1.0
    counts = Counter(result["classification"] for result in results)

    summary = {
        "schema_version": "1.0",
        "case_count": len(results),
        "classification_counts": dict(counts),
        "true_positive_codes": tp,
        "false_positive_codes": fp,
        "false_negative_codes": fn,
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "results": [{key: value for key, value in result.items() if key != "report"} for result in results],
    }
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Cases: {len(results)} | Exact: {counts['exact']} | Partial: {counts['partial']} | Missed: {counts['missed']}")
    print(f"Precision: {precision:.3f} | Recall: {recall:.3f} | F1: {f1:.3f}")
    failed = [result for result in results if result["classification"] != "exact"]
    for result in failed:
        print(f"FAIL {result['case_id']}: expected={result['expected_codes']} predicted={result['predicted_codes']}")
    if failed:
        print("BENCHMARK FAILED")
        return 1
    print("ALL EVALUATION CASES PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

