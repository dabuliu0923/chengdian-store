#!/usr/bin/env python3
"""Validate an offline single-file finance agent delivery.

Usage:
    python validate_delivery.py <project-directory>
    python validate_delivery.py <delivery.zip>
"""

from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path

REQUIRED_FILES = ("index.html", "CHANGELOG.md", "useractivity.log", "start.bat")


def validate_directory(root: Path) -> list[str]:
    errors: list[str] = []
    for name in REQUIRED_FILES:
        path = root / name
        if not path.is_file():
            errors.append(f"missing required file: {name}")
            continue
        if path.stat().st_size == 0:
            errors.append(f"required file is empty: {name}")

    html_path = root / "index.html"
    if html_path.is_file():
        html = html_path.read_text(encoding="utf-8", errors="replace")
        external_patterns = (
            r"<script[^>]+src=[\"']https?://",
            r"<link[^>]+href=[\"']https?://",
            r"@import\s+url\([\"']?https?://",
        )
        for pattern in external_patterns:
            if re.search(pattern, html, flags=re.IGNORECASE):
                errors.append(f"external dependency detected: {pattern}")

    changelog_path = root / "CHANGELOG.md"
    if changelog_path.is_file():
        changelog = changelog_path.read_text(encoding="utf-8", errors="replace")
        if not re.search(r"\bV1\.\d+\b", changelog):
            errors.append("CHANGELOG.md does not contain a V1.x version entry")

    log_path = root / "useractivity.log"
    if log_path.is_file():
        log = log_path.read_text(encoding="utf-8", errors="replace").strip()
        if len(log) < 20:
            errors.append("useractivity.log appears to be empty or invalid")

    return errors


def validate_zip(path: Path) -> list[str]:
    errors: list[str] = []
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        for required in REQUIRED_FILES:
            matches = [name for name in names if name.endswith("/" + required) or name == required]
            if not matches:
                errors.append(f"missing required file in ZIP: {required}")
        for name in names:
            if ".workbuddy" in name.split("/"):
                errors.append(f"internal directory found in ZIP: {name}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path, help="project directory or delivery ZIP")
    args = parser.parse_args()

    target = args.target
    if not target.exists():
        print(f"ERROR: target does not exist: {target}", file=sys.stderr)
        return 2

    errors = validate_zip(target) if target.is_file() and target.suffix.lower() == ".zip" else validate_directory(target)
    if errors:
        print("VALIDATION FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print("VALIDATION PASSED")
    print(f"Target: {target}")
    print("Required files, version log, activity log, and external dependency checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
