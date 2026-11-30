"""H2: do funds lead sentiment? Weekly cross-correlation of dF1 with dS1, lags -6..+6. PREREG H2, A2.

Lag convention: corr(dF1(w), dS1(w + k)); k > 0 = funds move first; k < 0 = sentiment first; k = 0 neither.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

from common import AAII_FIT_END, H2_END, H2_START, OUT, aaii, cftc_net, ndx_close

LAGS = range(-6, 7)


def s1_series() -> pd.DataFrame:
    a = aaii()
    nd = ndx_close(long=True)

    def close_on_or_before(d):
        s = nd[nd.index <= d]
        return s.iloc[-1] if len(s) else np.nan
    a["ndx_ret"] = [close_on_or_before(w) / close_on_or_before(w - pd.Timedelta(days=7)) - 1 for w in a["survey_wed"]]
    fit = a[(a["survey_wed"] <= AAII_FIT_END) & a["ndx_ret"].notna()]
    X = sm.add_constant(fit["ndx_ret"])
    m = sm.OLS(fit["bull_bear_spread"], X).fit()
    a["S1"] = a["bull_bear_spread"] - (m.params["const"] + m.params["ndx_ret"] * a["ndx_ret"])
    a["week"] = a["survey_wed"] + pd.Timedelta(days=2)  # Friday of the survey week
    a.attrs["fit"] = dict(const=m.params["const"], beta=m.params["ndx_ret"], r2=m.rsquared, n=int(m.nobs),
                          start=str(fit["survey_wed"].min().date()), end=str(fit["survey_wed"].max().date()))
    return a


def weekly_panel() -> pd.DataFrame:
    a = s1_series()
    net = cftc_net()
    F = net["F"]
    sd156 = F.rolling(156, min_periods=156).std()
    f = pd.DataFrame({"F": F, "sd156": sd156})
    f["week"] = f.index + pd.Timedelta(days=3)  # Tuesday -> Friday
    grid = pd.date_range(min(f["week"].min(), a["week"].min()), max(f["week"].max(), a["week"].max()), freq="W-FRI")
    P = pd.DataFrame(index=grid)
    P["F"] = f.set_index("week")["F"].reindex(grid)
    P["sd156"] = f.set_index("week")["sd156"].reindex(grid)
    s = a.drop_duplicates("week", keep="last").set_index("week")
    P["S1"] = s["S1"].reindex(grid)
    P["spread"] = s["bull_bear_spread"].reindex(grid)
    P["dF1"] = P["F"].diff() / P["sd156"]
    P["dS1"] = P["S1"].diff()
    P.attrs["fit"] = a.attrs["fit"]
    return P


def lag_stats(P: pd.DataFrame, k: int) -> dict:
    df = pd.DataFrame({"x": P["dF1"], "y": P["dS1"].shift(-k)})
    df = df[(df.index >= H2_START) & (df.index <= H2_END) & (df.index + pd.Timedelta(weeks=k) >= H2_START)
            & (df.index + pd.Timedelta(weeks=k) <= H2_END)].dropna()
    z = (df - df.mean()) / df.std()
    m = sm.OLS(z["y"], sm.add_constant(z["x"])).fit(cov_type="HAC", cov_kwds={"maxlags": 6, "kernel": "bartlett"})
    t = float(m.tvalues["x"])
    return dict(lag=k, corr=float(df["x"].corr(df["y"])), nw_t=t, p=float(2 * stats.norm.sf(abs(t))), n=len(df),
                nw_se=float(m.bse["x"]))


def run(ledger) -> dict:
    P = weekly_panel()
    P.to_csv(OUT / "h2_weekly_panel.csv")
    L = pd.DataFrame([lag_stats(P, k) for k in LAGS])
    L.to_csv(OUT / "h2_crosscorr.csv", index=False)
    pk = L.loc[L["corr"].abs().idxmax()]
    k, t = int(pk["lag"]), float(pk["nw_t"])
    if k > 0 and abs(t) > 2:
        v = "HOLDS"
    elif k < 0 and abs(t) > 2:
        v = "KILLED"
    else:
        v = "INCONCLUSIVE"
    for r in L.itertuples():
        ledger.add("H2", "cross-correlation dF1(w) vs dS1(w+k)", f"lag {r.lag:+d}", f"corr {r.corr:+.3f}, NW t {r.nw_t:+.2f}",
                   r.n, "peak lag" if r.lag == k else "", raw_p=r.p, family="BH")
    return dict(table=L, peak_lag=k, peak_corr=float(pk["corr"]), peak_t=t, peak_p=float(pk["p"]), rule_verdict=v,
                fit=P.attrs["fit"], n=int(pk["n"]))
