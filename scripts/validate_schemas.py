#!/usr/bin/env python3
"""Validate public examples against the repository JSON Schemas."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from jsonschema import Draft202012Validator
except ImportError as exc:  # pragma: no cover
    raise SystemExit("jsonschema is required: pip install jsonschema") from exc

PAIRS = [
    ("knowledge-base.schema.json", "examples/input/knowledge_base.json"),
    ("review-bundle.schema.json", "examples/input/review_bundle.json"),
    ("review-bundle.schema.json", "examples/input/knowledge_bundle.json"),
    ("review-bundle.schema.json", "examples/input/plan_bundle.json"),
    ("review-bundle.schema.json", "examples/input/knowledge_bundle.conflict.json"),
    ("review-bundle.schema.json", "examples/input/plan_bundle.unavailable.json"),
    ("review-bundle.schema.json", "examples/input/review_bundle.price-error.json"),
    ("review-bundle.schema.json", "examples/input/review_bundle.multi-error.json"),
    ("qc-report.schema.json", "examples/output/qc-report.json"),
    ("qc-report.schema.json", "examples/output/qc-report.knowledge.json"),
    ("qc-report.schema.json", "examples/output/qc-report.plan.json"),
    ("qc-report.schema.json", "examples/output/qc-report.knowledge-conflict.json"),
    ("qc-report.schema.json", "examples/output/qc-report.plan-unavailable.json"),
    ("qc-report.schema.json", "examples/output/qc-report.price-error.json"),
    ("qc-report.schema.json", "examples/output/qc-report.multi-error.json"),
]


def load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()

    failures = 0
    for schema_name, instance_name in PAIRS:
        schema = load(root / "schema" / schema_name)
        instance = load(root / instance_name)
        errors = sorted(
            Draft202012Validator(schema).iter_errors(instance),
            key=lambda error: list(error.path),
        )
        if errors:
            failures += 1
            for error in errors:
                print(f"SCHEMA ERROR {instance_name} at {list(error.path)}: {error.message}")
        else:
            print(f"SCHEMA VALID {instance_name}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
