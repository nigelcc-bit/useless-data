import functools
import subprocess

import numpy as np
import pandas as pd
import pytest

from src import analysis
from src.coding import code_row, event_signals
from src.config import DATA, MIN_DAYS, OUTCOMES, ROOT, STUDY
from src.events import load_events, regression_sample
from src.inference import WCR
from src.prices import PriceStore, fit_window, load_levels

L = pd.read_csv(DATA / "capex_guidance_ledger.csv")
EV = load_events()


def test_sample_shape():
    assert L.groupby(["reporter", "report_date"]).ngroups == 64
    assert len(EV) == 45 and EV["season"].nunique() == 16


def test_codes_follow_from_the_recorded_fields():
    for _, r in L.iterrows():
        a, b = code_row(r), r["code_final"]
        assert a == b or (np.isnan(a) and np.isnan(b)), (r["reporter"], r["report_date"], r["target_fy"])


def test_events_follow_from_the_ledger():
    s = event_signals(L)
    for _, e in EV.iterrows():
        assert s[str(e["event_date"].date())] == e["signal"]


def test_quotes_are_short():
    assert L["quote_under_15_words"].dropna().map(lambda q: len(q.split())).max() < 15


def test_every_event_has_a_full_estimation_window():
    st = PriceStore(EV["event_date"])
    for d in EV["event_date"]:
        f = fit_window(st, d, OUTCOMES["CUS_MEM"])
        assert f["n"] >= MIN_DAYS and np.isfinite(f["var"])


def test_no_email_address_in_tracked_or_new_files():
    fs = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", str(STUDY)], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    import re
    for f in filter(None, fs):
        t = (ROOT / f).read_bytes().decode("utf8", "ignore")
        assert not re.search(r"[\w.+-]+@(?:gmail|outlook|hotmail|icloud|yahoo|proton)\.\w+", t), f


def test_size_with_the_real_event_structure():
    """Rejection rate at a true zero, nominal 5%, must lie between 3% and 7%."""
    S = regression_sample(EV)
    m = WCR(S["RAISE"], S["season"], b=1999)
    rng = np.random.default_rng(11)
    season = pd.factorize(S["season"])[0]
    rej = [m.p_value(rng.normal(size=len(S)) + 0.5 * rng.normal(size=season.max() + 1)[season]) <= 0.05 for _ in range(3000)]
    assert 0.03 <= np.mean(rej) <= 0.07


def test_known_effect_is_recovered():
    S = regression_sample(EV)
    m, rng = WCR(S["RAISE"], S["season"], b=9), np.random.default_rng(12)
    est = [m.estimate(4 * S["RAISE"].to_numpy() + rng.normal(0, 3, len(S)))[0] for _ in range(500)]
    assert np.mean(est) == pytest.approx(4, abs=0.15)


def test_analysis_refuses_without_stage2():
    with pytest.raises(SystemExit):
        analysis.main([])


def test_stage2_dry_run_on_simulated_prices(tmp_path, monkeypatch):
    """The locked Stage 2 code runs end to end. Prices are random numbers on the real calendar,
    with +10 points added to custom silicon the day after each raise."""
    real = load_levels()
    rng = np.random.default_rng(5)
    mkt = rng.normal(0, 1, len(real))
    r = pd.DataFrame({c: mkt + rng.normal(0, 2, len(real)) for c in real.columns}, index=real.index)
    r["SPY"] = mkt
    for d in EV.loc[EV["signal"] == 1, "event_date"]:
        r.iloc[real.index.get_loc(d) + 1, [r.columns.get_loc("AVGO"), r.columns.get_loc("MRVL")]] += 10
    fake = 100 * (1 + r / 100).cumprod()
    monkeypatch.setattr(analysis, "PriceStore", functools.partial(PriceStore, levels=fake, locked=lambda: True))
    monkeypatch.setattr(analysis, "OUT", tmp_path)
    monkeypatch.setattr(analysis, "read_mode", lambda: "CONFIRMATORY")
    monkeypatch.setattr(analysis, "B", 999)
    analysis.main(["--stage2"])
    t = pd.read_csv(tmp_path / "tests_run.csv").set_index("test_id")
    import json
    res = json.loads((tmp_path / "results.json").read_text())
    assert res["H1"]["verdict"] == "SUPPORTED" and res["H1"]["b"] == pytest.approx(10, abs=2.5)
    assert res["H3"]["verdict"] == "NOT RESOLVED"
    assert {"H1", "H2", "H3", "M1"} <= set(t.index) and all(f"R{i}-H1" in t.index for i in range(1, 10))
    assert (tmp_path / "capex_events.csv").exists() and (tmp_path / "loso_h1.csv").exists()


def test_both_passes_apply_the_calendar_year_rule():
    """Rule C9 (added after the first coding pass): each pass coded it separately, with equal codes."""
    from src.build_ledger import load_pass
    a, b = load_pass("A"), load_pass("B")
    ia, ib = ([k for k in p.index if k[2].startswith("CY")] for p in (a, b))
    assert ia == ib == [("MSFT", d, "CY2026") for d in ("2026-04-29", "2026-07-29", "2026-10-28")]
    assert a.loc[ia, "code"].tolist() == b.loc[ib, "code"].tolist() == [1, 0, -1]


def test_mode_follows_from_the_gates():
    import json

    import yaml

    from src.config import DOCS, MDE_LIMIT
    r = pd.read_csv(DATA / "releases.csv")
    s = regression_sample(EV)
    pc = pd.read_csv(DATA / "price_check_days.csv")
    ok = (r["timing_shown"].all() and (r["release_time_et"] >= "16:00").all() and len(r) == 64
          and all(((s["RAISE"] == v).sum() >= 8 and s.loc[s["RAISE"] == v, "season"].nunique() >= 5) for v in (0, 1))
          and pc[["TXN_diff_pct", "ADI_diff_pct"]].abs().max().max() < 0.5 and len(pc) == 20
          and json.loads((DOCS / "capex_power.json").read_text())["detectable_effect_H1"] <= MDE_LIMIT)
    assert yaml.safe_load((STUDY / "config" / "mode.yaml").read_text())["mode"] == ("CONFIRMATORY" if ok else "DESCRIPTIVE")
