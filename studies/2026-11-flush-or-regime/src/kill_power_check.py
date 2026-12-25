"""Could the H2 and H3 tests have found the effect they were used to kill? (v3, 25 Dec 2026)

Descriptive, written after the results were known. Re-runs no pre-registered test. Inputs are committed
exhibits: h2_spread_series.csv, h2_forward_events.csv, h3_review_diagnostics.csv, h3_pvalue_check.csv.

    python -m src.kill_power_check
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

EX = Path(__file__).resolve().parents[1] / "outputs" / "exhibits"
COST = 0.003            # 30bp round trip, as in the study
H, SEM_H2 = 63, 0.03    # smallest effect that matters, chosen after the result was known
SEM_H3 = 0.05           # five more points of R-squared, chosen after the result was known
EPISODES = ["E3", "E4", "E5", "E6", "E7"]
DRAWS, SEED = 200_000, 7


def seesaw() -> dict:
    s = pd.read_csv(EX / "h2_spread_series.csv", parse_dates=["Date"]).set_index("Date")["spread_beta_neutral"]
    ev = pd.read_csv(EX / "h2_forward_events.csv", parse_dates=["date"]).dropna(subset=[f"fwd_{H}"])
    # rebuild each event's forward return from the spread series: sum of t+1 .. t+63
    cum = s.cumsum().to_numpy()
    pos = s.index.get_indexer(ev["date"])
    assert (pos >= 0).all()
    x = cum[pos + H] - cum[pos] - COST
    assert np.allclose(x, ev[f"fwd_{H}_net"], atol=1e-9), "event returns do not rebuild from the spread series"
    n, se = len(x), x.std(ddof=1) / np.sqrt(len(x))
    crit = stats.t.ppf(0.95, n - 1)
    # noise = every day's own 63-day forward spread return, centred on zero
    pool = cum[H:] - cum[:-H]
    pool = pool - pool.mean()
    draws = np.random.default_rng(SEED).choice(pool, (DRAWS, n))
    t = lambda a: a.mean(1) / (a.std(1, ddof=1) / np.sqrt(n))
    grid = np.arange(0.03, 0.30, 0.01)
    power = {round(float(g), 2): float((t(draws + g) > crit).mean()) for g in grid}
    return dict(n=n, mean_net=float(x.mean()), positive=int((x > 0).sum()), lo=float(x.mean() - crit * se),
                hi=float(x.mean() + crit * se), smallest_effect=SEM_H2, chance=power[SEM_H2],
                false_alarm=float((t(draws) > crit).mean()),
                mde80_t=float(se * (crit + stats.t.ppf(0.80, n - 1))),
                mde80_simulated=next(g for g, p in power.items() if p >= 0.80))


def crowding() -> dict:
    d = pd.read_csv(EX / "h3_review_diagnostics.csv").set_index("episode").loc[EPISODES]
    rows, rng = {}, np.random.default_rng(SEED)
    null, alt = np.zeros(DRAWS), np.zeros(DRAWS)
    for e, r in d.iterrows():
        n, df = int(r.n_complete), int(r.n_complete - r.n_params_excl_intercept - 1)
        nc = n * SEM_H3 / (1 - r.r2_primary - SEM_H3)      # noncentrality of a one-parameter F test
        rows[e] = dict(n=n, df=df, chance=float(stats.ncf.sf(stats.f.ppf(0.95, 1, df), 1, df, nc)))
        null += rng.chisquare(1, DRAWS) / (rng.chisquare(df, DRAWS) / df)
        alt += rng.noncentral_chisquare(1, nc, DRAWS) / (rng.chisquare(df, DRAWS) / df)
    p = pd.read_csv(EX / "h3_pvalue_check.csv")
    p = p[(p.block == "crowding_pc1") & p.episode.isin(EPISODES)].p_null_imposed
    assert len(p) == len(EPISODES)
    c = [v["chance"] for v in rows.values()]
    return dict(smallest_effect_r2=SEM_H3, by_episode=rows, chance_min=min(c), chance_max=max(c),
                pooled_chance=float((alt > np.quantile(null, 0.95)).mean()),
                pooled_fisher_p=float(stats.combine_pvalues(p)[1]))


if __name__ == "__main__":
    out = {"h2_seesaw": seesaw(), "h3_crowding": crowding()}
    (EX / "kill_power_check.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))
