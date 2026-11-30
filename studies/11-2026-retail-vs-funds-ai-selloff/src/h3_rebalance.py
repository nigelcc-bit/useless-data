"""H3 (descriptive): leveraged-ETF daily rebalancing flow = sum AUM(t-1) x (L^2 - L) x r(t). PREREG H3, A2."""
from __future__ import annotations

import numpy as np
import pandas as pd

from common import LEV, NASDAQ_FUNDS, OUT, SEMI_FUNDS, SP_FUNDS, pack_yahoo, proshares_wide, soxl_soxs_shares, yahoo


def rebalance_flow(aum_prev: pd.Series, lev: float, r: pd.Series) -> pd.Series:
    return aum_prev * (lev ** 2 - lev) * r


def daily() -> pd.DataFrame:
    aum = proshares_wide("aum")
    ndx = yahoo("yahoo_ndx_daily.csv")["close"]
    spx = yahoo("yahoo_gspc_daily.csv")["close"]
    qqq = yahoo("yahoo_qqq_daily.csv")
    smh, soxx = yahoo("yahoo_smh_daily.csv"), yahoo("yahoo_soxx_daily.csv")
    py = pack_yahoo()
    D = pd.DataFrame(index=ndx.loc["2018-01-02":].index)
    D["r_ndx"] = ndx.pct_change().reindex(D.index)
    D["r_spx"] = spx.pct_change().reindex(D.index)
    D["r_sox"] = py["^SOX"].pct_change().reindex(D.index)
    a = aum.reindex(D.index).ffill(limit=3).shift(1)  # AUM(t-1) on the NDX calendar
    for f in NASDAQ_FUNDS:
        D[f] = rebalance_flow(a[f], LEV[f], D["r_ndx"])
    for f in SP_FUNDS:
        D[f] = rebalance_flow(a[f], LEV[f], D["r_spx"])
    sh = soxl_soxs_shares()
    sox_aum = (sh * py[["SOXL", "SOXS"]].reindex(sh.index)).reindex(D.index).shift(1)
    for f in SEMI_FUNDS:
        D[f] = rebalance_flow(sox_aum[f], LEV[f], D["r_sox"])
    D["flow_nasdaq"] = D[NASDAQ_FUNDS].sum(axis=1, min_count=4)
    D["flow_sp"] = D[SP_FUNDS].sum(axis=1, min_count=4)
    D["flow_semis"] = D[SEMI_FUNDS].sum(axis=1, min_count=2)
    D["qqq_dollar_vol"] = (qqq["close"] * qqq["volume"]).reindex(D.index)
    D["semis_dollar_vol"] = (smh["close"] * smh["volume"] + soxx["close"] * soxx["volume"]).reindex(D.index)
    D["nasdaq_pct_qqq_vol"] = 100 * D["flow_nasdaq"] / D["qqq_dollar_vol"]
    D["semis_pct_proxy_vol"] = 100 * D["flow_semis"] / D["semis_dollar_vol"]
    return D


def scenario(D: pd.DataFrame, date: str) -> dict:
    aum = proshares_wide("aum")
    sh = soxl_soxs_shares()
    py = pack_yahoo()
    d = pd.Timestamp(date)
    out = dict(position_date=date)
    for grp, funds in [("nasdaq", NASDAQ_FUNDS), ("sp", SP_FUNDS)]:
        a = aum.loc[:d].iloc[-1]
        out[f"{grp}_flow_usd_bn"] = sum(a[f] * (LEV[f] ** 2 - LEV[f]) * -0.05 for f in funds) / 1e9
        out[f"{grp}_aum_usd_bn"] = sum(a[f] for f in funds) / 1e9
    s = sh.loc[:d].iloc[-1]
    px = py[["SOXL", "SOXS"]].loc[:d].iloc[-1]
    out["semis_flow_usd_bn"] = sum(s[f] * px[f] * (LEV[f] ** 2 - LEV[f]) * -0.05 for f in SEMI_FUNDS) / 1e9
    out["semis_aum_usd_bn"] = sum(s[f] * px[f] for f in SEMI_FUNDS) / 1e9
    qv = D["qqq_dollar_vol"].loc[:d].tail(20).mean()
    sv = D["semis_dollar_vol"].loc[:d].tail(20).mean()
    out["nasdaq_pct_qqq_20d_avg_vol"] = 100 * out["nasdaq_flow_usd_bn"] * 1e9 / qv
    out["semis_pct_proxy_20d_avg_vol"] = 100 * out["semis_flow_usd_bn"] * 1e9 / sv
    out["qqq_20d_avg_dollar_vol_bn"] = qv / 1e9
    out["semis_20d_avg_dollar_vol_bn"] = sv / 1e9
    return out


def run(ledger) -> dict:
    D = daily()
    D.to_csv(OUT / "h3_daily.csv")
    x = D["nasdaq_pct_qqq_vol"].dropna()
    big = D[D["r_ndx"].abs() >= 0.03]["nasdaq_pct_qqq_vol"].abs()
    s = D["semis_pct_proxy_vol"].dropna()
    summ = dict(n_days=len(x), median_abs_pct=float(x.abs().median()), p95_abs_pct=float(x.abs().quantile(0.95)),
                max_abs_pct=float(x.abs().max()), max_abs_date=str(x.abs().idxmax().date()),
                n_big_days=int(len(big)), median_abs_pct_big_days=float(big.median()),
                semis_n_days=len(s), semis_median_abs_pct=float(s.abs().median()),
                semis_max_abs_pct=float(s.abs().max()), semis_max_abs_date=str(s.abs().idxmax().date()))
    sc = pd.DataFrame([scenario(D, "2026-10-06"), scenario(D, "2026-11-27")])
    sc.to_csv(OUT / "h3_scenario.csv", index=False)
    pd.Series(summ).to_csv(OUT / "h3_summary.csv")
    ledger.add("H3", "rebalancing flow as % of QQQ dollar volume (descriptive)", "2018-now daily",
               f"median |flow| {summ['median_abs_pct']:.2f}% of QQQ $vol; days with |NDX|>=3%: {summ['median_abs_pct_big_days']:.1f}%",
               summ["n_days"], "descriptive, no p-value")
    ledger.add("H3", "-5% day scenario", "positions 2026-10-06 vs 2026-11-27",
               f"Nasdaq {sc.nasdaq_flow_usd_bn[0]:.1f} -> {sc.nasdaq_flow_usd_bn[1]:.1f} $bn; semis {sc.semis_flow_usd_bn[0]:.1f} -> {sc.semis_flow_usd_bn[1]:.1f} $bn",
               2, "descriptive, no p-value")
    return dict(summary=summ, scenario=sc)
