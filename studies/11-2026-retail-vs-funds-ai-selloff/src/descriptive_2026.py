"""Oct-Nov 2026 episode: DESCRIPTIVE only (examined in chat before registration). No test, no p-value."""
from __future__ import annotations

import pandas as pd

from common import OUT, RAW, cftc_net, ndx_close, proshares_wide, soxl_soxs_shares

BASE = pd.Timestamp("2026-10-06")


def run(ledger, h2_panel: pd.DataFrame) -> dict:
    nd = ndx_close()
    sh = proshares_wide("shares_out")[["TQQQ", "SQQQ"]].join(soxl_soxs_shares(), how="outer")
    sh = sh.loc["2026-08-01":].ffill()
    idx = sh.div(sh.loc[:BASE].iloc[-1]) * 100
    idx.to_csv(OUT / "desc_2026_lev_shares_indexed.csv")
    rp = pd.read_csv(RAW / "2_retail_flow" / "retail_proxy_weekly_2025_now.csv", parse_dates=["week_ending"])
    hf = pd.read_csv(RAW / "1_hedge_fund_positioning" / "hf_positioning_quoted_figures_sep_nov_2026.csv")
    hf["date"] = pd.to_datetime(hf["period_end_or_date"].str[:10])
    net = cftc_net().loc["2026-08-01":]
    w = h2_panel.loc["2026-08-28":"2026-11-27", ["F", "dF1", "spread", "S1", "dS1"]].copy()
    w["ndx_week_ret_pct"] = [100 * (nd.loc[:d].iloc[-1] / nd.loc[:d - pd.Timedelta(days=7)].iloc[-1] - 1) for d in w.index]
    w = w.join(rp.set_index("week_ending")[["net_bullish_lev_flow_usd_m"]], how="left")
    w.to_csv(OUT / "desc_2026_weekly.csv")
    hi_date = nd.loc["2026-09-01":"2026-11-27"].idxmax()
    tr = nd.loc[hi_date:"2026-11-27"]
    lo_date = tr.idxmin()
    sel = w.loc[hi_date:lo_date + pd.Timedelta(days=6)]
    lev_cum = float(sel["net_bullish_lev_flow_usd_m"].sum())
    first_neg_lev = sel.index[sel["net_bullish_lev_flow_usd_m"] < 0]
    first_hf_sell = hf[hf["metric"].str.contains("selling|cut|reduction", case=False) & (hf["date"] >= "2026-09-01")]["date"].min()
    es0, es1 = net["ES"].loc[:BASE].iloc[-1], net["ES"].iloc[-1]
    nq0, nq1 = net["NQ"].loc[:BASE].iloc[-1], net["NQ"].iloc[-1]
    F = cftc_net()["F"]
    sd = F.rolling(156, min_periods=156).std()
    out = dict(
        ndx_high_date=str(hi_date.date()), ndx_high=float(nd[hi_date]), ndx_low_date=str(lo_date.date()),
        ndx_low=float(nd[lo_date]), ndx_drawdown_pct=float(100 * (nd[lo_date] / nd[hi_date] - 1)),
        ndx_last=float(nd.iloc[-1]), ndx_last_date=str(nd.index[-1].date()),
        tqqq_shares_m_base=float(sh["TQQQ"].loc[:BASE].iloc[-1] / 1e6), tqqq_shares_m_last=float(sh["TQQQ"].iloc[-1] / 1e6),
        sqqq_shares_m_base=float(sh["SQQQ"].loc[:BASE].iloc[-1] / 1e6), sqqq_shares_m_last=float(sh["SQQQ"].iloc[-1] / 1e6),
        soxl_shares_m_base=float(sh["SOXL"].loc[:BASE].iloc[-1] / 1e6), soxl_shares_m_last=float(sh["SOXL"].iloc[-1] / 1e6),
        soxs_shares_m_base=float(sh["SOXS"].loc[:BASE].iloc[-1] / 1e6), soxs_shares_m_last=float(sh["SOXS"].iloc[-1] / 1e6),
        net_bullish_lev_flow_high_to_low_usd_bn=lev_cum / 1e3,
        weeks_high_to_low=len(sel), weeks_net_bullish_negative=int(len(first_neg_lev)),
        first_quoted_hf_selling=str(first_hf_sell.date()),
        cftc_es_net_base=float(es0), cftc_es_net_last=float(es1), cftc_nq_net_base=float(nq0), cftc_nq_net_last=float(nq1),
        cftc_last_report=str(net.index[-1].date()),
        cftc_F_change_sd=float((F.iloc[-1] - F.loc[:BASE].iloc[-1]) / sd.loc[:BASE].iloc[-1]),
        soxs_peak_index=float(idx["SOXS"].loc[BASE:].max()), soxs_peak_date=str(idx["SOXS"].loc[BASE:].idxmax().date()),
        net_bullish_lev_flow_3wk_to_9oct_usd_bn=float(rp.set_index("week_ending").loc["2026-09-19":"2026-10-09", "net_bullish_lev_flow_usd_m"].sum() / 1e3),
        aaii_spread_min_sep_nov=float(w["spread"].min()), aaii_spread_min_week=str(w["spread"].idxmin().date()),
    )
    pd.Series(out).to_csv(OUT / "desc_2026_summary.csv")
    hf[["date", "data_owner", "metric", "value", "unit", "reported_by"]].to_csv(OUT / "desc_2026_hf_events.csv", index=False)
    ledger.add("DESC", "Oct-Nov 2026 episode", "descriptive only (seen in chat before registration)",
               f"TQQQ shares {out['tqqq_shares_m_base']:.0f}m -> {out['tqqq_shares_m_last']:.0f}m; net bullish lev flow high-to-low {out['net_bullish_lev_flow_high_to_low_usd_bn']:+.1f}bn",
               out["weeks_high_to_low"], "descriptive, no test")
    return dict(summary=out, weekly=w, indexed=idx, hf=hf, retail_proxy=rp)
