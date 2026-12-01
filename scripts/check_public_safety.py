#!/usr/bin/env python3
"""Reject obvious customer identifiers before publishing the public repository."""
from __future__ import annotations

import argparse
from pathlib import Path

FORBIDDEN = [
    "derucci",
    "crescendia",
    "万邑通",
    "欧德玛",
    "韶音",
    "fengchen@polarisspheretech.com",
]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", nargs="?", default=".")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    violations: list[tuple[Path, int, str]] = []

    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.name == "check_public_safety.py":
            continue
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for line_number, line in enumerate(lines, start=1):
            lowered = line.lower()
            for term in FORBIDDEN:
                if term.lower() in lowered:
                    violations.append((path.relative_to(root), line_number, term))
                    break

    if violations:
        for path, line_number, term in violations:
            print(f"FORBIDDEN TERM {term!r}: {path}:{line_number}")
        return 1
    print("PUBLIC SAFETY CHECK PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
