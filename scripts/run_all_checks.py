#!/usr/bin/env python3
"""Run the complete public validation suite and write a compact MT-facing report."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def run(command: list[str], root: Path) -> tuple[int, str]:
    completed = subprocess.run(
        command,
        cwd=root,
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=True,
        check=False,
    )
    output = "\n".join(part.strip() for part in [completed.stdout, completed.stderr] if part.strip())
    return completed.returncode, output or "(no output)"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", default="evals/validation-report.md")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    python = sys.executable

    commands: list[tuple[str, list[str]]] = [
        ("Compile Python sources", [python, "-m", "compileall", "-q", "scripts", "evals", "skill/scripts"]),
        (
            "Generate knowledge-base report",
            [
                python,
                "scripts/qc_check.py",
                "examples/input/knowledge_bundle.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--output",
                "examples/output/qc-report.knowledge.json",
                "--markdown",
                "examples/output/qc-report.knowledge.md",
            ],
        ),
        (
            "Generate knowledge-conflict report",
            [
                python,
                "scripts/qc_check.py",
                "examples/input/knowledge_bundle.conflict.json",
                "--knowledge",
                "examples/input/knowledge_base.conflict.json",
                "--output",
                "examples/output/qc-report.knowledge-conflict.json",
                "--markdown",
                "examples/output/qc-report.knowledge-conflict.md",
            ],
        ),
        (
            "Generate plan report",
            [
                python,
                "scripts/qc_check.py",
                "examples/input/plan_bundle.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--output",
                "examples/output/qc-report.plan.json",
                "--markdown",
                "examples/output/qc-report.plan.md",
            ],
        ),
        (
            "Generate plan-unavailable report",
            [
                python,
                "scripts/qc_check.py",
                "examples/input/plan_bundle.unavailable.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--output",
                "examples/output/qc-report.plan-unavailable.json",
                "--markdown",
                "examples/output/qc-report.plan-unavailable.md",
            ],
        ),
        (
            "Generate clean report",
            [
                python,
                "scripts/qc_check.py",
                "examples/input/review_bundle.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--output",
                "examples/output/qc-report.json",
                "--markdown",
                "examples/output/qc-report.md",
            ],
        ),
        (
            "Generate price-error report",
            [
                python,
                "scripts/qc_check.py",
                "examples/input/review_bundle.price-error.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--output",
                "examples/output/qc-report.price-error.json",
                "--markdown",
                "examples/output/qc-report.price-error.md",
            ],
        ),
        (
            "Generate multi-issue report",
            [
                python,
                "scripts/qc_check.py",
                "examples/input/review_bundle.multi-error.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--output",
                "examples/output/qc-report.multi-error.json",
                "--markdown",
                "examples/output/qc-report.multi-error.md",
            ],
        ),
        (
            "Run 33-case benchmark",
            [python, "scripts/run_evals.py", "evals/cases.jsonl", "--output", "evals/results.json"],
        ),
        ("Validate JSON Schemas", [python, "scripts/validate_schemas.py", "."]),
        (
            "Validate example bundles",
            [
                python,
                "scripts/validate_bundle.py",
                "examples/input/review_bundle.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--report",
                "examples/output/qc-report.json",
            ],
        ),
        (
            "Validate knowledge and plan bundles",
            [
                python,
                "scripts/validate_bundle.py",
                "examples/input/knowledge_bundle.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--report",
                "examples/output/qc-report.knowledge.json",
            ],
        ),
        (
            "Validate plan bundle",
            [
                python,
                "scripts/validate_bundle.py",
                "examples/input/plan_bundle.json",
                "--knowledge",
                "examples/input/knowledge_base.json",
                "--report",
                "examples/output/qc-report.plan.json",
            ],
        ),
        ("Public data safety scan", [python, "scripts/check_public_safety.py", "."]),
    ]

    results: list[dict[str, Any]] = []
    for label, command in commands:
        code, output = run(command, root)
        display_command = ["python", *command[1:]] if command and command[0] == python else command
        results.append({"label": label, "command": " ".join(display_command), "code": code, "output": output})
        print(f"\n== {label} ==")
        print(output)
        if code != 0:
            break

    passed = sum(item["code"] == 0 for item in results)
    failed = len(results) - passed
    benchmark_path = root / "evals" / "results.json"
    benchmark = json.loads(benchmark_path.read_text(encoding="utf-8")) if benchmark_path.exists() else {}
    report_path = root / args.report
    report_path.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Validation Report",
        "",
        f"- Generated: `{datetime.now(timezone.utc).isoformat()}`",
        f"- Result: **{'PASS' if failed == 0 else 'FAIL'}**",
        f"- Checks passed: {passed}/{len(commands)}",
        f"- Benchmark cases: {benchmark.get('case_count', 'n/a')}",
        f"- Benchmark exact classifications: {benchmark.get('classification_counts', {}).get('exact', 'n/a')}",
        f"- Precision: {benchmark.get('precision', 'n/a')}",
        f"- Recall: {benchmark.get('recall', 'n/a')}",
        f"- F1: {benchmark.get('f1', 'n/a')}",
        "",
        "## Commands",
        "",
    ]
    for item in results:
        emoji = "PASS" if item["code"] == 0 else "FAIL"
        lines.append(f"### {emoji} - {item['label']}")
        lines.append("")
        lines.append("```text")
        lines.append(item["command"])
        lines.append("```")
        lines.append("")
        lines.append("```text")
        lines.extend(item["output"].splitlines())
        lines.append("```")
        lines.append("")
    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    if failed:
        print(f"\nVALIDATION FAILED: {failed} check(s) failed")
        return 1
    print("\nALL CHECKS PASSED")
    print(f"Report: {report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
