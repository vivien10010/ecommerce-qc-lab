#!/usr/bin/env python3
"""Validate the minimum contracts used by the deterministic QC workflow."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def validate_bundle(bundle: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in ("schema_version", "artifact", "plan", "detected"):
        if key not in bundle:
            errors.append(f"bundle missing required key: {key}")
    if "artifact" in bundle:
        for key in ("id", "type"):
            if key not in bundle["artifact"]:
                errors.append(f"bundle.artifact missing: {key}")
    if bundle.get("schema_version") not in {None, "1.0", "1.1"}:
        errors.append("bundle.schema_version must be 1.1")
    if bundle.get("artifact", {}).get("type") not in {"knowledge", "plan", "article", "cross_stage"}:
        errors.append("bundle.artifact.type must be knowledge, plan, article, or cross_stage")
    detected = bundle.get("detected", {})
    for key in ("claims", "links", "images", "sections"):
        if key in detected and not isinstance(detected[key], list):
            errors.append(f"bundle.detected.{key} must be a list")
    return errors


def validate_knowledge(knowledge: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in ("schema_version", "facts"):
        if key not in knowledge:
            errors.append(f"knowledge missing required key: {key}")
    if knowledge.get("schema_version") not in {None, "1.0", "1.1"}:
        errors.append("knowledge.schema_version must be 1.1")
    for index, fact in enumerate(knowledge.get("facts", [])):
        for key in ("id", "type", "value", "status"):
            if key not in fact:
                errors.append(f"knowledge.facts[{index}] missing: {key}")
    return errors


def validate_report(report: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required = ("schema_version", "artifact_id", "overall_status", "quality_score", "summary", "issues", "passed_checks", "metrics", "next_action")
    for key in required:
        if key not in report:
            errors.append(f"report missing required key: {key}")
    for index, item in enumerate(report.get("issues", [])):
        for key in ("id", "code", "severity", "stage", "location", "problem", "evidence", "fix_suggestion", "root_cause"):
            if key not in item:
                errors.append(f"report.issues[{index}] missing: {key}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("bundle")
    parser.add_argument("--knowledge")
    parser.add_argument("--report")
    args = parser.parse_args()

    def read(path: str) -> dict[str, Any]:
        return json.loads(Path(path).read_text(encoding="utf-8"))

    errors = validate_bundle(read(args.bundle))
    if args.knowledge:
        errors.extend(validate_knowledge(read(args.knowledge)))
    if args.report:
        errors.extend(validate_report(read(args.report)))
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print("VALID")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
