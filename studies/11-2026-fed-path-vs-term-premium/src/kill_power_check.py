"""90% ranges for H1, H4a and H5a under both models, and the chance of finding the smallest effect that matters.

Written for v2 (25 Dec 2026), after the results were known. Descriptive: re-runs no pre-registered test and writes
nothing to the test ledger. Uses the study's own loaders and models on the frozen data in data/raw/.

    python -m src.kill_power_check
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from src import load
from src.common import BP, END_2026, OUT
from src.h4_oil import START_2026, nw, weekly_panel
from src.h5_fomc import BASE, day_table, ols_hc1

Z = stats.norm.ppf(0.95)
SEM_OIL, SEM_FED = 20.0, 0.20   # bp per unit of log oil; bp per bp of the 2-year. Chosen after the results were known


def rng90(b: float, se: float, sem: float) -> dict:
    return dict(slope=b, se=se, lo=b - Z * se, hi=b + Z * se, smallest_effect=sem, chance=float(stats.norm.cdf(sem / se - Z)))


def h1() -> dict:
    a, k = load.acm(), load.kim_wright()
    out = {}
    for name, y, tp in [("ACM", a["ACMY10"], a["ACMTP10"]), ("KW", k["KWY10"], k["KWTP10"])]:
        d = pd.concat([y, tp], axis=1, keys=["y", "tp"]).dropna()
        c = (d.loc[END_2026] - d.loc["2025-12-31"]) * BP
        # every start from 15 Dec 2025 to 15 Jan 2026 against every end from 15 Oct to 13 Nov 2026
        s, e = d["2025-12-15":"2026-01-15"], d["2026-10-15":"2026-11-13"]
        sh = np.subtract.outer(e.tp.values, s.tp.values) / np.subtract.outer(e.y.values, s.y.values)
        out[name] = dict(dy_bp=c.y, dtp_bp=c.tp, share=c.tp / c.y, bp_short_of_half=c.y / 2 - c.tp,
                         date_pairs=int(sh.size), share_min=float(sh.min()), share_max=float(sh.max()),
                         pairs_above_half=int((sh > 0.5).sum()))
    out["models_differ_by_bp"] = out["KW"]["dtp_bp"] - out["ACM"]["dtp_bp"]
    return out


def h4() -> dict:
    out = {}
    for name, tp in [("ACM", load.acm()["ACMTP10"]), ("KW", load.fred()["THREEFYTP10"])]:
        d = weekly_panel(tp)[0]
        d = d[d.index >= START_2026]
        f = nw(d["d_tp_bp"], d[["dln_wti"]])
        out[name] = dict(n=int(f.nobs), t=float(f.tvalues["dln_wti"]), **rng90(float(f.params["dln_wti"]), float(f.bse["dln_wti"]), SEM_OIL))
    return out


def h5() -> dict:
    df, _ = day_table()
    dates = pd.to_datetime(df["date"])
    base = df[(dates >= BASE[0]) & (dates <= BASE[1])]
    out = {}
    for name, col in [("ACM", "d_acm_tp10"), ("KW", "d_kw_tp10")]:
        f, n = ols_hc1(base, col, "d_dgs2")
        out[name] = dict(n=n, t=float(f.tvalues["d_dgs2"]), **rng90(float(f.params["d_dgs2"]), float(f.bse["d_dgs2"]), SEM_FED))
    return out


if __name__ == "__main__":
    out = {"h1_share": h1(), "h4a_oil": h4(), "h5a_fed_days": h5()}
    (OUT / "kill_power_check.json").write_text(json.dumps(out, indent=2, default=float) + "\n")
    print(json.dumps(out, indent=2, default=float))
