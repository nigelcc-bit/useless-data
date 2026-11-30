"""Tests for scripts/prereg.py in a throwaway git repo (needs the cipherlab extra)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("cipherlab")

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "prereg.py"
SPEC = "# PREREG\n\nDate frozen: 30 Nov 2026\n\nH1: something.\n\n## Revisions\n"


def sh(repo: Path, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "GIT_AUTHOR_NAME": "scratch", "GIT_AUTHOR_EMAIL": "scratch@example.invalid",
           "GIT_COMMITTER_NAME": "scratch", "GIT_COMMITTER_EMAIL": "scratch@example.invalid"}
    return subprocess.run(args, cwd=repo, capture_output=True, text=True, env=env)


def git(repo: Path, *args: str) -> None:
    r = sh(repo, "git", *args)
    assert r.returncode == 0, r.stderr


def commit_all(repo: Path, msg: str) -> None:
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)


def prereg(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return sh(repo, sys.executable, str(SCRIPT), *args)


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    git(tmp_path, "init", "-q", "-b", "main")
    git(tmp_path, "config", "commit.gpgsign", "false")
    tmpl = tmp_path / "studies" / "_template" / "outputs"
    tmpl.mkdir(parents=True)
    (tmpl / "tests_run.csv").write_text("test_id,hypothesis\n")
    study = tmp_path / "studies" / "12-2026-demo"
    (study / "outputs").mkdir(parents=True)
    (study / "outputs" / "tests_run.csv").write_text("test_id,hypothesis\n")  # template copy
    (study / "PREREG.md").write_text(SPEC)
    commit_all(tmp_path, "scaffold")
    return tmp_path


STUDY = "studies/12-2026-demo"


def lock_and_commit(repo: Path, *extra: str) -> None:
    r = prereg(repo, "lock", STUDY, *extra)
    assert r.returncode == 0, r.stderr
    commit_all(repo, "lock")


def history(repo: Path) -> list[dict]:
    lines = (repo / STUDY / "prereg_history.jsonl").read_text().splitlines()
    return [json.loads(x) for x in lines]


def test_lock_then_verify_passes(repo):
    lock_and_commit(repo)
    r = prereg(repo, "verify", STUDY)
    assert r.returncode == 0 and "OK" in r.stdout
    assert history(repo)[0]["kind"] == "lock" and history(repo)[0]["n"] == 1


def test_one_character_edit_fails_verify(repo):
    lock_and_commit(repo)
    p = repo / STUDY / "PREREG.md"
    p.write_text(p.read_text().replace("H1: something.", "H1: somethinG."))
    r = prereg(repo, "verify", "--all")
    assert r.returncode == 1 and "MISMATCH" in r.stdout


def test_trailing_newline_still_passes(repo):
    lock_and_commit(repo)
    p = repo / STUDY / "PREREG.md"
    p.write_text(p.read_text() + "\n\n")
    assert prereg(repo, "verify", STUDY).returncode == 0


def test_amend_with_dated_revision_passes(repo):
    lock_and_commit(repo)
    p = repo / STUDY / "PREREG.md"
    p.write_text(p.read_text() + "\n## Revision 30 Nov 2026\n\nAdded H2.\n")
    r = prereg(repo, "amend", STUDY)
    assert r.returncode == 0, r.stderr
    assert history(repo)[-1]["n"] == 2 and history(repo)[-1]["kind"] == "amend"
    assert prereg(repo, "verify", STUDY).returncode == 0


def test_amend_editing_earlier_line_is_refused(repo):
    lock_and_commit(repo)
    p = repo / STUDY / "PREREG.md"
    p.write_text(p.read_text().replace("H1: something.", "H1: something else.")
                 + "\n## Revision 30 Nov 2026\n\nChanged H1.\n")
    r = prereg(repo, "amend", STUDY)
    assert r.returncode == 1 and "line 5" in r.stderr
    assert len(history(repo)) == 1


def test_amend_without_dated_heading_is_refused(repo):
    lock_and_commit(repo)
    p = repo / STUDY / "PREREG.md"
    p.write_text(p.read_text() + "\nSome new rule.\n## Revision\n")
    r = prereg(repo, "amend", STUDY)
    assert r.returncode == 1 and "dated heading" in r.stderr


def test_lock_twice_is_refused(repo):
    lock_and_commit(repo)
    r = prereg(repo, "lock", STUDY)
    assert r.returncode == 1 and "amend" in r.stderr


def test_order_check_passes_when_results_follow_lock(repo):
    lock_and_commit(repo)
    (repo / STUDY / "outputs" / "result.csv").write_text("x\n1\n")
    commit_all(repo, "results")
    r = prereg(repo, "order-check", "--all")
    assert r.returncode == 0, r.stdout


def test_order_check_fails_when_results_precede_lock(repo):
    (repo / STUDY / "outputs" / "result.csv").write_text("x\n1\n")
    commit_all(repo, "results first")
    lock_and_commit(repo)
    r = prereg(repo, "order-check", "--all")
    assert r.returncode == 1 and "result.csv" in r.stdout


def test_retro_locked_study_is_skipped_by_order_check(repo):
    (repo / STUDY / "outputs" / "result.csv").write_text("x\n1\n")
    commit_all(repo, "results first")
    lock_and_commit(repo, "--retro")
    r = prereg(repo, "order-check", "--all")
    assert r.returncode == 0 and "SKIP (retro-lock)" in r.stdout


def test_order_check_ignores_scaffolding_before_lock(repo):
    out = repo / STUDY / "out"
    out.mkdir()
    (out / "tests_run.csv").write_text("test_id,hypothesis\n")  # template content, other folder
    (repo / STUDY / "outputs" / ".gitkeep").write_text("")
    commit_all(repo, "scaffolding")
    lock_and_commit(repo)
    r = prereg(repo, "order-check", "--all")
    assert r.returncode == 0, r.stdout
