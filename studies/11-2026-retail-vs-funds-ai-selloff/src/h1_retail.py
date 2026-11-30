"""H1: retail absorbs (supports B). R1/R2 per episode, verdict rule, Beta(1,1) posterior. PREREG H1, A2."""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from common import (OUT, R1_FUNDS, R2_FUNDS, cftc_net, on_or_before, proshares_wide, soxl_soxs_shares)


def pct(s: pd.Series, d0, d1) -> float:
    a, b = on_or_before(s, d0), on_or_before(s, d1)
    return (b / a - 1) * 100 if a and a == a else np.nan


def f1_change(net: pd.DataFrame, d0, d1) -> float:
    F = net["F"]
    sd = F.rolling(156, min_periods=156).std()
    return (on_or_before(F, d1) - on_or_before(F, d0)) / on_or_before(sd, d0)


def run(ledger) -> dict:
    E = pd.read_csv(OUT / "episodes.csv", parse_dates=["high_date", "trough_date"])
    sh = proshares_wide("shares_out")
    aum = proshares_wide("aum")
    sox = soxl_soxs_shares()
    net = cftc_net()
    rows = []
    for e in E.itertuples():
        r = dict(episode=e.episode, high_date=e.high_date.date(), trough_date=e.trough_date.date(), depth_pct=e.depth_pct)
        for f in R1_FUNDS + R2_FUNDS:
            r[f] = pct(sh[f], e.high_date, e.trough_date)
        r["R1"] = np.mean([r[f] for f in R1_FUNDS])
        r["R2"] = np.mean([r[f] for f in R2_FUNDS])
        w1 = np.array([on_or_before(aum[f], e.high_date) for f in R1_FUNDS])
        w2 = np.array([on_or_before(aum[f], e.high_date) for f in R2_FUNDS])
        r["R1_aumw"] = float(np.dot(w1 / w1.sum(), [r[f] for f in R1_FUNDS]))
        r["R2_aumw"] = float(np.dot(w2 / w2.sum(), [r[f] for f in R2_FUNDS]))
        if e.high_date >= sox.index.min():
            r["SOXL"] = pct(sox["SOXL"], e.high_date, e.trough_date)
            r["SOXS"] = pct(sox["SOXS"], e.high_date, e.trough_date)
            r["R1_sox"] = np.mean([r[f] for f in R1_FUNDS] + [r["SOXL"]])
            r["R2_sox"] = np.mean([r[f] for f in R2_FUNDS] + [r["SOXS"]])
        r["F1_sd"] = f1_change(net, e.high_date, e.trough_date)
        rows.append(r)
    T = pd.DataFrame(rows)
    T.to_csv(OUT / "h1_episodes.csv", index=False)

    def verdict(r1, r2):
        n = int(r1.notna().sum())
        k = int((r1 > 0).sum())
        j = int((r2 < 0).sum())
        share1, share2 = k / n, j / n
        if share1 >= 0.70 and share2 >= 0.60:
            v = "HOLDS"
        elif share1 < 0.50:
            v = "KILLED"
        else:
            v = "WEAK"
        post = stats.beta(1 + k, 1 + n - k)
        p = float(stats.binom.sf(k - 1, n, 0.5))  # P(X >= k)
        return dict(n=n, k_r1_up=k, k_r2_down=j, share_r1_up=share1, share_r2_down=share2, rule_verdict=v,
                    post_mean=post.mean(), ci90_lo=post.ppf(0.05), ci90_hi=post.ppf(0.95), p_binom=p)

    prim = verdict(T["R1"], T["R2"])
    rob = verdict(T["R1_aumw"], T["R2_aumw"])
    sub = T.dropna(subset=["R1_sox"])
    soxv = verdict(sub["R1_sox"], sub["R2_sox"]) if len(sub) else None
    ledger.add("H1", "R1>0 share and R2<0 share", "primary (equal-weight, 12 episodes)",
               f"R1 up {prim['k_r1_up']}/{prim['n']}, R2 down {prim['k_r2_down']}/{prim['n']}", prim["n"],
               prim["rule_verdict"], raw_p=prim["p_binom"], family="BH")
    ledger.add("H1", "R1>0 share and R2<0 share", "robustness (AUM-weighted)",
               f"R1 up {rob['k_r1_up']}/{rob['n']}, R2 down {rob['k_r2_down']}/{rob['n']}", rob["n"], rob["rule_verdict"],
               raw_p=rob["p_binom"])
    if soxv:
        ledger.add("H1", "R1>0 share and R2<0 share", "robustness (SOXL/SOXS added; episodes 10-12, prior only n<8)",
                   f"R1 up {soxv['k_r1_up']}/{soxv['n']}, R2 down {soxv['k_r2_down']}/{soxv['n']}", soxv["n"],
                   "PRIOR ONLY (n<8)", raw_p=soxv["p_binom"])
    out = dict(primary=prim, aum_weighted=rob, sox_variant=soxv)
    pd.DataFrame(out).T.to_csv(OUT / "h1_summary.csv")
    return out
