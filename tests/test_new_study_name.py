"""new_study.py must create YYYY-MM-<slug> folders (final naming rule)."""
import importlib.util
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load():
    spec = importlib.util.spec_from_file_location("new_study", ROOT / "scripts" / "new_study.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_new_study_uses_year_month(tmp_path, monkeypatch):
    mod = _load()
    (tmp_path / "studies").mkdir()
    shutil.copytree(ROOT / "studies" / "_template", tmp_path / "studies" / "_template")
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(mod, "TEMPLATE", tmp_path / "studies" / "_template")
    assert mod.main(["demo-slug"]) == 0
    made = [p.name for p in (tmp_path / "studies").iterdir() if p.name != "_template"]
    assert len(made) == 1
    assert re.fullmatch(r"\d{4}-\d{2}-demo-slug", made[0]), made[0]


def test_slug_with_date_prefix_is_refused(tmp_path, monkeypatch):
    mod = _load()
    monkeypatch.setattr(mod, "ROOT", tmp_path)
    assert mod.main(["2026-12-demo"]) == 2
    assert mod.main(["12-2026-demo"]) == 2
