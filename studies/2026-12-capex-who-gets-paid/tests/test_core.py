import math

import numpy as np
import pandas as pd
import pytest

from src.coding import code_row, cohen_kappa, event_signals
from src.config import OUTCOMES
from src.inference import WCR
from src.prices import EventReturnGuard, PriceStore, abnormal, fit_window
from src.verdict import verdict

TICK = ["AVGO", "MRVL", "MU", "NVDA", "SPY", "TXN", "ADI"]


def fake_levels(n=400, seed=1):
    rng = np.random.default_rng(seed)
    m = rng.normal(0, 1, n)
    r = {t: m + rng.normal(0, 1.5, n) for t in TICK} | {"SPY": m}
    return pd.DataFrame({k: 100 * np.cumprod(1 + v / 100) for k, v in r.items()}, index=pd.bdate_range("2023-01-02", periods=n))


# ---- event-return guard
@pytest.mark.parametrize("k", range(0, 6))
def test_guard_blocks_T_to_T5(k):
    lv = fake_levels()
    s = PriceStore([lv.index[200]], lv)
    with pytest.raises(EventReturnGuard):
        s.returns([lv.index[200 + k]])


def test_guard_allows_other_days_and_needs_both_keys():
    lv = fake_levels()
    T = lv.index[200]
    s = PriceStore([T], lv)
    s.returns([lv.index[199], lv.index[206]])
    for stage2, locked in [(True, False), (False, True)]:
        with pytest.raises(EventReturnGuard):
            abnormal(PriceStore([T], lv, stage2=stage2, locked=lambda v=locked: v), T, 1, OUTCOMES["CUS_MEM"])
    assert np.isfinite(abnormal(PriceStore([T], lv, stage2=True, locked=lambda: True), T, 1, OUTCOMES["CUS_MEM"]))


def test_window_is_120_nonevent_days_ending_T_minus_6():
    lv = fake_levels()
    s = PriceStore([lv.index[150], lv.index[200]], lv)
    w = s.window(lv.index[200])
    assert len(w) == 120 and w.max() == 194 and not s.guarded[w].any()


def test_no_look_ahead():
    lv = fake_levels()
    T = lv.index[200]
    full = fit_window(PriceStore([T], lv), T, OUTCOMES["CUS_MEM"])
    for cut in (195, 201, 260):
        cutlv = lv.iloc[:max(cut, 201)].copy()
        cutlv.iloc[195:] = np.nan
        f = fit_window(PriceStore([T], cutlv), T, OUTCOMES["CUS_MEM"])
        assert np.allclose(f["coef"], full["coef"]) and f["var"] == pytest.approx(full["var"])


def test_known_abnormal_return_is_recovered():
    lv = fake_levels()
    r = lv.pct_change()
    r.iloc[201, r.columns.get_loc("AVGO")] += 0.10
    lv2 = (1 + r.fillna(0)).cumprod() * 100
    T = lv.index[200]
    g = lambda L: abnormal(PriceStore([T], L, stage2=True, locked=lambda: True), T, 1, OUTCOMES["CUS_MEM"])  # noqa: E731
    assert g(lv2) - g(lv) == pytest.approx(5.0, abs=1e-6)


# ---- coding rules
def R(t, mid=None, prior=None, base=None, direction=None):
    return {"statement_type": t, "midpoint": mid, "prior_midpoint": prior, "base_prev": base, "direction": direction}


@pytest.mark.parametrize("row,exp", [
    (R("R", 101.0, 100), 0), (R("R", 101.1, 100), 1), (R("R", 98.9, 100), -1), (R("R", 99.0, 100), 0),
    (R("F", 160, 100, 50), 1), (R("F", 170, 100, 50), 1), (R("F", 120, 100, 50), -1), (R("F", 155, 100, 50), 0),
    (R("Q", direction="higher"), 1), (R("Q", direction="lower"), -1), (R("Q", direction="same"), 0),
    (R("Q", direction="unclear"), 0), (R("N"), 0)])
def test_code_rules(row, exp):
    assert code_row(row) == exp


def test_na_and_event_aggregation():
    assert math.isnan(code_row(R("NA")))
    led = pd.DataFrame({"report_date": ["d1", "d1", "d1", "d2", "d3", "d3"], "reporter": ["A", "A", "B", "A", "A", "B"],
                        "code_final": [1, 1, -1, np.nan, 1, np.nan]})
    s = event_signals(led)
    assert s["d1"] == 0 and math.isnan(s["d2"]) and s["d3"] == 1


def test_kappa():
    assert cohen_kappa([1, 0, 1, 0], [1, 0, 1, 0]) == (1.0, 1.0)
    assert cohen_kappa([1, 1, 0, 0], [1, 0, 1, 0]) == (0.5, 0.0)


# ---- inference
def test_estimate_matches_statsmodels_cluster_wls():
    import statsmodels.api as sm
    rng = np.random.default_rng(3)
    d, g, w = rng.integers(0, 2, 45), np.repeat(np.arange(15), 3), rng.uniform(0.5, 2, 45)
    y = 1 + 2 * d + rng.normal(size=45)
    m = sm.WLS(y, sm.add_constant(d), weights=w).fit(cov_type="cluster", cov_kwds={"groups": g}, use_t=True)
    b, se = WCR(d, g, w, b=9).estimate(y)
    assert b == pytest.approx(m.params[1]) and se == pytest.approx(m.bse[1])


def test_bootstrap_equals_brute_force_restricted():
    rng = np.random.default_rng(4)
    d, g, w = rng.integers(0, 2, 24), np.repeat(np.arange(8), 3), rng.uniform(0.5, 2, 24)
    y = d + rng.normal(size=24)
    m = WCR(d, g, w, b=199)
    abar = np.sum(w * y) / np.sum(w)            # null imposed: intercept only
    t = abs(np.divide(*m.estimate(y)))
    ts = [abs(np.divide(*m.estimate(abar + (y - abar) * v[g]))) for v in m.V]
    assert m.p_value(y) == pytest.approx((1 + sum(x >= t - 1e-12 for x in ts)) / 200)


def test_interval_inverts_test():
    rng = np.random.default_rng(5)
    d, g = np.tile([0, 1, 1], 15), np.repeat(np.arange(15), 3)
    y = 5 * d + rng.normal(size=45)
    m = WCR(d, g, b=1999)
    lo, hi = m.interval(y)
    assert lo < 5 < hi and m.p_value(y, lo - .02) <= 0.05 and m.p_value(y, (lo + hi) / 2) > 0.05


def test_influence_is_exact_deletion():
    rng = np.random.default_rng(6)
    d, g, w = rng.integers(0, 2, 30), np.repeat(np.arange(10), 3), rng.uniform(0.5, 2, 30)
    y = rng.normal(size=30)
    m = WCR(d, g, w, b=9)
    k = np.arange(30) != 7
    assert m.influence(y)[7] == pytest.approx(m.estimate(y)[0] - WCR(d[k], g[k], w[k], b=9).estimate(y[k])[0])


# ---- verdicts
@pytest.mark.parametrize("args,exp", [
    (("DESCRIPTIVE", 9, .001, .003, True), "DESCRIPTIVE ONLY"), (("CONFIRMATORY", 9, .001, .003, False), "FRAGILE"),
    (("CONFIRMATORY", 9, .001, .003, True), "SUPPORTED"), (("CONFIRMATORY", -9, .001, .003, True), "OPPOSITE SIGN"),
    (("CONFIRMATORY", 9, .2, .3, True), "NOT RESOLVED"), (("CONFIRMATORY", 9, .04, .12, True), "NOT RESOLVED")])
def test_verdict(args, exp):
    assert verdict(*args) == exp


# ---- Romano-Wolf stepdown
def test_romano_wolf_matches_a_hand_worked_case():
    from src.inference import romano_wolf
    a, b = np.array([1., 2., 3., 0.]), np.array([0., 5., 1., 0.])
    # largest |t| is a = 2.5: max(a, b) = 1, 5, 3, 0 -> 2 of 4 at or above -> 3/5
    # then b = 0.5 alone: 0, 5, 1, 0 -> 2 of 4 -> 3/5
    assert romano_wolf({"a": (2.5, a), "b": (0.5, b)}) == {"a": 0.6, "b": 0.6}


def test_romano_wolf_properties_and_shared_draws():
    from src.inference import romano_wolf
    rng = np.random.default_rng(8)
    d, g = np.tile([0, 1, 1], 12), np.repeat(np.arange(12), 3)
    x, z = rng.normal(size=36) + 1.5 * d, rng.normal(size=36)
    ys = {"H2": x, "H3": z, "H1": x + z}
    eng = {k: WCR(d, g, rng.uniform(.5, 2, 36), b=999) for k in ys}
    assert all(np.array_equal(eng["H1"].V, e.V) for e in eng.values())
    ts = {k: eng[k].tstats(ys[k]) for k in ys}
    rw, raw = romano_wolf(ts), {k: eng[k].p_value(ys[k]) for k in ys}
    assert all(rw[k] >= raw[k] - 1e-12 for k in ys)
    o = sorted(ys, key=lambda k: -ts[k][0])
    assert rw[o[0]] <= rw[o[1]] <= rw[o[2]] and rw[o[2]] <= 3 * max(raw.values())
