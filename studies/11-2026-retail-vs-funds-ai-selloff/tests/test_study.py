"""Fixture gates and unit checks for Study 6."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import common  # noqa: E402
import episodes  # noqa: E402
import h3_rebalance  # noqa: E402

RAW = ROOT / "data" / "raw"


def test_episodes_match_prereg_list():
    E = episodes.episodes(episodes.load_ndx())
    assert len(E) == 12
    assert list(E["high_date"].astype(str)) == [
        "2018-01-26", "2018-08-29", "2019-05-03", "2020-02-19", "2020-09-02", "2021-02-12",
        "2021-11-19", "2023-07-18", "2024-07-10", "2025-02-19", "2025-10-29", "2026-06-02"]
    assert list(E["trough_date"].astype(str)) == [
        "2018-02-08", "2018-12-24", "2019-06-03", "2020-03-20", "2020-09-23", "2021-03-08",
        "2022-12-28", "2023-10-26", "2024-08-07", "2025-04-08", "2026-03-30", "2026-07-29"]


def test_tqqq_upload_equals_pack():
    u = pd.read_csv(RAW / "proshares_TQQQ_historical_nav_2010_now_upload.csv", parse_dates=["Date"])
    p = common.proshares()
    m = p[p.ticker == "TQQQ"].merge(u, left_on="date", right_on="Date")
    assert len(m) == 2239
    assert (m["shares_out"] == m["Shares Outstanding (000)"] * 1000).all()
    assert np.allclose(m["nav"], m["NAV"])


def test_cftc_pull_matches_pack_overlap():
    m = pd.read_csv(RAW / "cftc_tff_futures_es_nq_2014_now.csv")
    m["date"] = m["report_date_as_yyyy_mm_dd"].str[:10]
    p = pd.read_csv(RAW / "1_hedge_fund_positioning" / "cftc_tff_equity_index_futures_weekly_2022_now.csv",
                    dtype={"cftc_contract_market_code": str})
    k = m.merge(p, on=["date", "cftc_contract_market_code"], suffixes=("_m", "_p"))
    assert len(k) == 510
    assert (k["lev_money_positions_long_m"] == k["lev_money_positions_long_p"]).all()
    assert (k["lev_money_positions_short_m"] == k["lev_money_positions_short_p"]).all()


def test_cftc_splice_continuous():
    n = common.cftc_net()
    assert n[["ES", "NQ"]].loc["2014-01-07":"2026-11-17"].notna().all().all()
    gaps = n.index.to_series().diff().dt.days.dropna()
    assert gaps.max() <= 14


def test_rebalance_formula_signs():
    r = pd.Series([-0.05])
    a = pd.Series([1e9])
    for lev, mult in [(3, 6), (2, 2), (-1, 2), (-2, 6), (-3, 12)]:
        f = h3_rebalance.rebalance_flow(a, lev, r).iloc[0]
        assert f == pytest.approx(-0.05 * mult * 1e9)  # every geared fund sells on a down day


def test_aaii_survey_wednesday():
    a = common.aaii()
    assert (a["survey_wed"].dt.weekday == 2).all()
    assert ((a["date"] - a["survey_wed"]).dt.days.between(0, 6)).all()


def test_lag_convention_positive_means_funds_first():
    import h2_leadlag
    idx = pd.date_range("2018-01-05", periods=300, freq="W-FRI")
    rng = np.random.default_rng(7)
    x = rng.normal(size=300)
    P = pd.DataFrame({"dF1": x, "dS1": np.r_[np.zeros(2), x[:-2]]}, index=idx)  # sentiment copies funds 2 weeks later
    assert h2_leadlag.lag_stats(P, 2)["corr"] > 0.99
