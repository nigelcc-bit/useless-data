#!/usr/bin/env python3
"""Scaffold a new study from studies/_template/.

Usage:
    python scripts/new_study.py <slug> [--area {equity,crypto}]

Creates studies/MM-YYYY-<slug>/ (equity, default) or
crypto-archives/studies/MM-YYYY-<slug>/ (crypto) from studies/_template/ (UTC month-year).
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "studies" / "_template"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "slug",
        help="short kebab-case study slug (e.g. flush-or-regime)",
    )
    parser.add_argument(
        "--area",
        choices=["equity", "crypto"],
        default="equity",
        help="equity -> studies/ (default); crypto -> crypto-archives/studies/",
    )
    args = parser.parse_args(argv)
    slug = args.slug.strip().lower().replace("_", "-")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
        print(f"invalid slug: {args.slug!r} (use kebab-case)", file=sys.stderr)
        return 2
    if re.match(r"^\d{2}-\d{4}-", slug) or re.match(r"^\d{4}-\d{2}-", slug):
        print("pass the slug only; MM-YYYY- is added automatically", file=sys.stderr)
        return 2

    stamp = datetime.now(timezone.utc).strftime("%m-%Y")
    parent = ROOT / ("crypto-archives/studies" if args.area == "crypto" else "studies")
    dest = parent / f"{stamp}-{slug}"
    if dest.exists():
        print(f"already exists: {dest}", file=sys.stderr)
        return 1
    if not TEMPLATE.is_dir():
        print(f"missing template: {TEMPLATE}", file=sys.stderr)
        return 1

    shutil.copytree(TEMPLATE, dest)
    readme = dest / "README.md"
    if readme.exists():
        text = readme.read_text()
        text = text.replace("{{STUDY_SLUG}}", slug).replace("{{STUDY_DIR}}", dest.name)
        readme.write_text(text)
    rel = dest.relative_to(ROOT)
    print(rel)
    print(f"Next: fill in {rel}/PREREG.md, then run python scripts/prereg.py lock {rel} "
          "and commit the lock on its own, before computing anything.")
    print("Reminder: when results are in, add or update this study's section in FINDINGS.md "
          "and run python scripts/check_findings.py.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
