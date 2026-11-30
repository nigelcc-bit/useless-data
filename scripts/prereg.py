#!/usr/bin/env python3
"""Hash-lock study pre-registrations (wrapper around cipherlab.prereg).

The locked file in a study folder is PREREG.md if it exists, otherwise SPEC.md.
Enforces RESEARCH_PROTOCOL.md rule 1: the pre-registration is frozen before results,
and every revision is dated and keeps the original text.

Usage:
    python scripts/prereg.py lock <study_dir> [--retro]
    python scripts/prereg.py amend <study_dir>
    python scripts/prereg.py verify [<study_dir> ...] [--all]
    python scripts/prereg.py order-check [<study_dir> ...] [--all]   # needs full git history

Paths are relative to the current directory; --all scans studies/*/ and
crypto-archives/studies/*/ under the git root of the current directory (skipping _template).

Exit codes: 0 ok, 1 check failed (mismatch, order violation, refused amend), 2 usage error.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

try:
    from cipherlab import __version__ as CIPHERLAB_VERSION
    from cipherlab import prereg as cl
except ImportError:  # pragma: no cover - exercised only without the extra installed
    sys.exit('cipherlab is not installed: pip install -e ".[prereg]" '
             '(or "cipherlab @ git+https://github.com/nigelcc-bit/cipher-lab@v0.1.0")')

SPEC_NAMES = ("PREREG.md", "SPEC.md")
HISTORY = "prereg_history.jsonl"
STUDY_PARENTS = ("studies", "crypto-archives/studies")
RESULT_DIRS = ("outputs", "out")
TEMPLATE = "studies/_template"
MONTHS = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)[a-z]*"
DATE_RE = re.compile(rf"\b\d{{1,2}} {MONTHS} \d{{4}}\b|\b\d{{4}}-\d{{2}}-\d{{2}}\b")
HEADING_RE = re.compile(r"^## (?:Revision|Deviation)\b")


class Refused(Exception):
    """A check failed; message is printed and the command exits 1."""


# ---------------------------------------------------------------- helpers

def git(root: Path, *args: str, check: bool = True) -> str:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def git_bytes(root: Path, *args: str) -> bytes | None:
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def repo_root(start: Path) -> Path:
    r = subprocess.run(["git", "-C", str(start), "rev-parse", "--show-toplevel"],
                       capture_output=True, text=True)
    return Path(r.stdout.strip()) if r.returncode == 0 else start.resolve()


def spec_file(study: Path) -> Path | None:
    for name in SPEC_NAMES:
        if (study / name).is_file():
            return study / name
    return None


def rel(root: Path, p: Path) -> str:
    return p.resolve().relative_to(root.resolve()).as_posix()


def read_history(study: Path) -> list[dict]:
    h = study / HISTORY
    if not h.exists():
        return []
    return [json.loads(line) for line in h.read_text(encoding="utf-8").splitlines() if line.strip()]


def append_history(study: Path, entry: dict) -> None:
    with (study / HISTORY).open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def canonical_of_bytes(data: bytes) -> bytes:
    """cipherlab's canonical form of in-memory content (via a temp file, no reimplementation)."""
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "spec.md"
        p.write_bytes(data)
        return cl.canonical_bytes(p)


def all_studies(root: Path) -> list[Path]:
    out = []
    for parent in STUDY_PARENTS:
        d = root / parent
        if d.is_dir():
            out += sorted(p for p in d.iterdir() if p.is_dir() and not p.name.startswith("_"))
    return out


def resolve_studies(args, root: Path) -> list[Path]:
    if args.all:
        return all_studies(root)
    if not args.study_dirs:
        raise SystemExit("give one or more study dirs, or --all")
    return [Path(s).resolve() for s in args.study_dirs]


def first_diff(old: bytes, new: bytes) -> tuple[int, str, str]:
    a = old.decode("utf-8", "replace").split("\n")
    b = new.decode("utf-8", "replace").split("\n")
    for i, (x, y) in enumerate(zip(a, b), start=1):
        if x != y:
            return i, x, y
    i = min(len(a), len(b))
    return i + 1, a[i] if i < len(a) else "<end of file>", b[i] if i < len(b) else "<end of file>"


# ---------------------------------------------------------------- commands

def cmd_lock(study: Path, retro: bool) -> int:
    spec = spec_file(study)
    if spec is None:
        raise Refused(f"{study}: no PREREG.md or SPEC.md to lock")
    if cl.lock_path(spec).exists():
        raise Refused(f"{cl.lock_path(spec)} already exists. To change the pre-registration, "
                      f"append a dated '## Revision' section and run: "
                      f"python scripts/prereg.py amend {study}")
    rec = cl.commit(spec)
    kind = "retro-lock" if retro else "lock"
    append_history(study, {"n": 1, "file": spec.name, "sha256": rec["sha256"],
                           "committed_utc": rec["committed_utc"], "kind": kind,
                           "cipherlab_version": rec.get("cipherlab_version", CIPHERLAB_VERSION)})
    print(f"{kind}: {spec} sha256 {rec['sha256']}")
    if retro:
        print("Retro-lock: this proves the content from now on, not that it was written "
              "before the existing results. order-check skips this study.")
    print(f"Next: commit {cl.lock_path(spec).name} and {HISTORY} in their own commit, "
          f"before any results.")
    return 0


def cmd_amend(study: Path) -> int:
    spec = spec_file(study)
    if spec is None:
        raise Refused(f"{study}: no PREREG.md or SPEC.md")
    lock = cl.lock_path(spec)
    if not lock.exists():
        raise Refused(f"{study}: not locked yet; run: python scripts/prereg.py lock {study}")
    root = repo_root(study)
    lock_rel, spec_rel = rel(root, lock), rel(root, spec)
    commit = git(root, "log", "-n", "1", "--format=%H", "--", lock_rel).strip()
    if not commit:
        raise Refused(f"{lock_rel} is not committed yet. Commit the lock before amending.")
    old_raw = git_bytes(root, "show", f"{commit}:{spec_rel}")
    lock_raw = git_bytes(root, "show", f"{commit}:{lock_rel}")
    if old_raw is None or lock_raw is None:
        raise Refused(f"history is inconsistent: {spec_rel} or its lock is missing at {commit[:12]}")
    old = canonical_of_bytes(old_raw)
    locked_sha = json.loads(lock_raw)["sha256"]
    if hashlib.sha256(old).hexdigest() != locked_sha:
        raise Refused(f"history is inconsistent: {spec_rel} at {commit[:12]} does not hash to "
                      f"the lock committed there ({locked_sha}).")
    new = cl.canonical_bytes(spec)
    if new == old:
        raise Refused(f"{spec_rel} is unchanged since the last lock; nothing to amend.")
    if not new.startswith(old):
        n, was, now = first_diff(old, new)
        raise Refused(
            f"refused: {spec_rel} changes locked text (first difference at line {n}).\n"
            f"  locked: {was!r}\n  now:    {now!r}\n"
            "Locked text is never edited. Restore it and add the change as a dated "
            "'## Revision <date>' (or '## Deviation <date>') section at the end of the file.")
    added = new[len(old):].decode("utf-8", "replace").splitlines()
    if not any(HEADING_RE.match(line) and DATE_RE.search(line) for line in added):
        raise Refused(
            f"refused: the text appended to {spec_rel} has no dated heading. Start it with a "
            "line like '## Revision 30 Nov 2026' or '## Deviation 2026-11-30'.")
    rec = cl.commit(spec, force=True)
    hist = read_history(study)
    n = (max((h.get("n", 0) for h in hist), default=0)) + 1
    append_history(study, {"n": n, "file": spec.name, "sha256": rec["sha256"],
                           "committed_utc": rec["committed_utc"], "kind": "amend",
                           "cipherlab_version": rec.get("cipherlab_version", CIPHERLAB_VERSION)})
    print(f"amend #{n}: {spec} sha256 {rec['sha256']}")
    print(f"Next: commit {spec.name}, {lock.name} and {HISTORY} together.")
    return 0


def cmd_verify(studies: list[Path], root: Path) -> int:
    bad = 0
    for study in studies:
        name = rel(root, study) if study.resolve().is_relative_to(root.resolve()) else str(study)
        spec = spec_file(study)
        if spec is None or not cl.lock_path(spec).exists():
            print(f"UNLOCKED (legacy)  {name}")
            continue
        ok, expected, actual = cl.check(spec)
        kind = (read_history(study) or [{}])[0].get("kind", "?")
        if ok:
            print(f"OK ({kind})  {name}/{spec.name}  {actual}")
        else:
            bad += 1
            print(f"MISMATCH  {name}/{spec.name}\n  expected {expected}\n  actual   {actual}")
    return 1 if bad else 0


EMPTY_BLOB = "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"  # git hash of an empty file


def _template_blobs(root: Path, commit: str) -> set[str]:
    """Blob hashes of every file in studies/_template/ at ``commit`` (empty if absent)."""
    out = git(root, "ls-tree", "-r", commit, "--", TEMPLATE, check=False)
    return {line.split()[2] for line in out.splitlines() if line.strip()}


def _results_commits(root: Path, study_rel: str) -> dict[str, list[str]]:
    """commit -> files under outputs/ or out/ that it added or changed. Ignores empty files
    (e.g. .gitkeep) and files whose content still matches a studies/_template/ file (at that
    commit or at HEAD), wherever they sit, since those are scaffolding rather than results."""
    paths = [f"{study_rel}/{d}" for d in RESULT_DIRS]
    log = git(root, "log", "--format=>%H", "--name-status", "--diff-filter=AMRC", "--", *paths)
    head_tmpl = _template_blobs(root, "HEAD")
    out: dict[str, list[str]] = {}
    commit = None
    for line in log.splitlines():
        if line.startswith(">"):
            commit = line[1:]
            continue
        if not line.strip() or commit is None:
            continue
        f = line.split("\t")[-1]
        blob = git(root, "rev-parse", f"{commit}:{f}", check=False).strip()
        if blob == EMPTY_BLOB or blob in head_tmpl or blob in _template_blobs(root, commit):
            continue
        out.setdefault(commit, []).append(f)
    return out


def cmd_order_check(studies: list[Path], root: Path) -> int:
    if git(root, "rev-parse", "--is-shallow-repository").strip() == "true":
        print("order-check needs full git history (actions/checkout fetch-depth: 0)")
        return 2
    bad = 0
    for study in studies:
        study_rel = rel(root, study)
        hist = read_history(study)
        if not hist:
            print(f"SKIP (unlocked)  {study_rel}")
            continue
        if hist[0].get("kind") != "lock":
            print(f"SKIP ({hist[0].get('kind')})  {study_rel}")
            continue
        spec = spec_file(study)
        lock_rel = rel(root, cl.lock_path(spec))
        added = git(root, "log", "--diff-filter=A", "--format=%H", "--", lock_rel).split()
        lock_commit = added[-1] if added else None
        offenders = []
        for c, files in _results_commits(root, study_rel).items():
            if lock_commit is None or c == lock_commit:
                offenders.append((c, files))
                continue
            r = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor",
                                lock_commit, c])
            if r.returncode != 0:
                offenders.append((c, files))
        if offenders:
            bad += 1
            where = lock_commit[:12] if lock_commit else "not committed"
            print(f"FAIL  {study_rel}: results not committed after the lock ({where})")
            for c, files in offenders:
                print(f"  {c[:12]}: {', '.join(files)}")
        else:
            print(f"OK  {study_rel} (lock {lock_commit[:12] if lock_commit else '-'})")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("lock", help="hash-lock a study's PREREG.md / SPEC.md")
    p.add_argument("study_dir")
    p.add_argument("--retro", action="store_true",
                   help="study already has results: lock proves content from now on only")
    p = sub.add_parser("amend", help="re-lock after an appended, dated revision")
    p.add_argument("study_dir")
    for name in ("verify", "order-check"):
        p = sub.add_parser(name)
        p.add_argument("study_dirs", nargs="*")
        p.add_argument("--all", action="store_true")
    args = ap.parse_args(argv)

    root = repo_root(Path.cwd())
    try:
        if args.cmd == "lock":
            return cmd_lock(Path(args.study_dir).resolve(), args.retro)
        if args.cmd == "amend":
            return cmd_amend(Path(args.study_dir).resolve())
        studies = resolve_studies(args, root)
        if args.cmd == "verify":
            return cmd_verify(studies, root)
        return cmd_order_check(studies, root)
    except Refused as e:
        print(e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
