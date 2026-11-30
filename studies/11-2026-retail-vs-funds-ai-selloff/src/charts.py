"""Six charts; each title states the finding (computed from results)."""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from common import OUT, ndx_close  # noqa: E402

BLUE, ORANGE, RED, GREEN, GREY = "#3b6ea5", "#d08c2e", "#b03a2e", "#3a8a4f", "#888888"


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.tick_params(labelsize=8)


def timeline(desc, h2):
    nd = ndx_close().loc["2026-08-15":]
    s = desc["summary"]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 6.5), sharex=True, gridspec_kw={"height_ratios": [2, 1.3]})
    a1.plot(nd.index, nd.values, color=BLUE, lw=1.4)
    hf = desc["hf"]
    hf = hf[hf["metric"].str.contains("selling|cut|reduction", case=False)]
    for k, r in enumerate(hf.itertuples()):
        y = nd.loc[:r.date].iloc[-1]
        a1.scatter(r.date, y, color=RED, zorder=3, s=22, label="hedge-fund selling reported (quoted figures; context)" if k == 0 else None)
    a1.legend(frameon=False, fontsize=7.5, loc="lower left")
    a1.set_ylabel("Nasdaq-100")
    _style(a1)
    rp = desc["retail_proxy"].set_index("week_ending").loc["2026-08-15":]
    v = rp["net_bullish_lev_flow_usd_m"] / 1e3
    a2.bar(v.index, v.values, width=5, color=np.where(v > 0, GREEN, RED))
    a2.axhline(0, color=GREY, lw=0.7)
    a2.set_ylabel("net bullish lev. ETF\nflow, $bn / week")
    a2.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    _style(a2)
    pre = rp.loc["2026-09-19":"2026-10-09", "net_bullish_lev_flow_usd_m"].sum() / 1e3
    a1.set_title(f"2026 (descriptive): leveraged-ETF flow was net bearish ({pre:+.1f}bn) in the three weeks to 9 Oct, around the 6 Oct high;\n"
                 f"hedge-fund selling was reported from {pd.Timestamp(s['first_quoted_hf_selling']):%d %b}; dip-buyers then added "
                 f"{s['net_bullish_lev_flow_high_to_low_usd_bn']:+.1f}bn from the high to the 20 Nov low", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(OUT / "2026_timeline.png", dpi=150)
    plt.close(fig)


def lev_shares(desc):
    idx = desc["indexed"]
    s = desc["summary"]
    fig, ax = plt.subplots(figsize=(10, 4.5))
    for c, col in zip(["TQQQ", "SOXL", "SQQQ", "SOXS"], [GREEN, "#2f6b3a", RED, "#7a2a20"]):
        ax.plot(idx.index, idx[c], label=c, color=col, lw=1.5, ls="-" if c in ("TQQQ", "SOXL") else "--")
    ax.axhline(100, color=GREY, lw=0.7)
    ax.axvline(pd.Timestamp("2026-10-06"), color=GREY, lw=0.7, ls=":")
    ax.set_ylabel("shares outstanding, 6 Oct 2026 = 100")
    ax.legend(frameon=False, fontsize=8)
    _style(ax)
    sx = idx["SOXS"].loc["2026-10-06":]
    ax.set_title(f"Retail leaned in: TQQQ shares {s['tqqq_shares_m_base']:.0f}m to {s['tqqq_shares_m_last']:.0f}m and SOXL "
                 f"{s['soxl_shares_m_base']:.0f}m to {s['soxl_shares_m_last']:.0f}m since 6 Oct; SQQQ shrank, but SOXS first rose to "
                 f"{sx.max():.0f} ({sx.idxmax():%d %b}) before collapsing", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(OUT / "2026_lev_shares.png", dpi=150)
    plt.close(fig)


def episodes_bars(h1):
    T = pd.read_csv(OUT / "h1_episodes.csv")
    p = h1["primary"]
    x = np.arange(len(T))
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.bar(x - 0.2, T["R1"], 0.4, color=GREEN, label="R1 leveraged long shares, % change")
    ax.bar(x + 0.2, T["R2"], 0.4, color=RED, label="R2 leveraged inverse shares, % change")
    ax.axhline(0, color=GREY, lw=0.7)
    ax.set_xticks(x, [f"{d[:7]}\n{dd:.0f}%" for d, dd in zip(T["high_date"], T["depth_pct"])], fontsize=7.5)
    ax.set_ylabel("% change, NDX high to trough")
    ax.legend(frameon=False, fontsize=8)
    _style(ax)
    ax.set_title(f"H1 {p['rule_verdict']}: leveraged long shares rose in {p['k_r1_up']} of {p['n']} Nasdaq selloffs, inverse shares fell in "
                 f"{p['k_r2_down']} of {p['n']} (posterior share {p['post_mean']:.0%}, 90% {p['ci90_lo']:.0%}-{p['ci90_hi']:.0%})", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(OUT / "episodes_r1_r2.png", dpi=150)
    plt.close(fig)


def crosscorr(h2):
    L = h2["table"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    cols = [GREY if k == 0 else (BLUE if k > 0 else ORANGE) for k in L["lag"]]
    ax.bar(L["lag"], L["corr"], color=cols)
    ax.plot(L["lag"], 1.96 * L["nw_se"], color=GREY, ls="--", lw=0.9, label="+/-1.96 Newey-West se")
    ax.plot(L["lag"], -1.96 * L["nw_se"], color=GREY, ls="--", lw=0.9)
    ax.axhline(0, color=GREY, lw=0.7)
    ax.set_xticks(list(L["lag"]))
    ax.set_xlabel("lag k (weeks): corr(fund change at w, sentiment change at w+k); k>0 funds first (blue), k<0 sentiment first (orange)",
                  fontsize=8)
    ax.legend(frameon=False, fontsize=8)
    _style(ax)
    who = "funds first" if h2["peak_lag"] > 0 else "sentiment first" if h2["peak_lag"] < 0 else "same week"
    ax.set_title(f"H2 {h2['rule_verdict']}: peak at lag {h2['peak_lag']:+d} ({who}), corr {h2['peak_corr']:+.2f}, "
                 f"NW t {h2['peak_t']:+.2f}, n={h2['n']} weeks", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(OUT / "h2_crosscorr.png", dpi=150)
    plt.close(fig)


def rebalance(h3):
    D = pd.read_csv(OUT / "h3_daily.csv", index_col=0, parse_dates=True)
    sc = h3["scenario"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5), gridspec_kw={"width_ratios": [3, 1.2]})
    a1.plot(D.index, D["semis_pct_proxy_vol"], color=ORANGE, lw=0.5, alpha=0.6, label="SOXL+SOXS / (SMH+SOXX) $ volume (proxy, 2025+)")
    a1.plot(D.index, D["nasdaq_pct_qqq_vol"], color=BLUE, lw=0.5, label="Nasdaq lev. funds / QQQ $ volume")
    a1.axhline(0, color=GREY, lw=0.7)
    a1.set_ylabel("rebalancing flow, % of daily $ volume")
    a1.legend(frameon=False, fontsize=7.5)
    _style(a1)
    lab = ["6 Oct", "27 Nov"]
    x = np.arange(2)
    a2.bar(x - 0.2, sc["nasdaq_flow_usd_bn"], 0.4, color=BLUE, label="Nasdaq funds")
    a2.bar(x + 0.2, sc["semis_flow_usd_bn"], 0.4, color=ORANGE, label="SOXL+SOXS")
    a2.set_xticks(x, lab)
    a2.set_ylabel("forced flow on a -5% day, $bn")
    a2.legend(frameon=False, fontsize=7.5)
    _style(a2)
    s = h3["summary"]
    fig.suptitle(f"H3 (descriptive): rebalancing is usually small (median {s['median_abs_pct']:.1f}% of QQQ $ volume) but a -5% day would force\n"
                 f"${-sc['nasdaq_flow_usd_bn'][1]:.1f}bn Nasdaq + ${-sc['semis_flow_usd_bn'][1]:.1f}bn semis selling on 27 Nov positions "
                 f"(vs ${-sc['nasdaq_flow_usd_bn'][0]:.1f}bn + ${-sc['semis_flow_usd_bn'][0]:.1f}bn on 6 Oct)", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(OUT / "h3_rebalance.png", dpi=150)
    plt.close(fig)


def aaii_flows(desc):
    w = desc["weekly"].loc["2026-01-01":] if len(desc["weekly"].loc["2026-01-01":]) else desc["weekly"]
    P = pd.read_csv(OUT / "h2_weekly_panel.csv", index_col=0, parse_dates=True).loc["2026-01-02":"2026-11-27"]
    rp = desc["retail_proxy"].set_index("week_ending").loc["2026-01-01":]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(P.index, P["S1"] * 100, color=ORANGE, lw=1.4, label="AAII bull-bear spread, residual on NDX week (pp)")
    ax.axhline(0, color=GREY, lw=0.7)
    ax.set_ylabel("AAII residual spread, pp", color=ORANGE)
    _style(ax)
    b = ax.twinx()
    v = rp["net_bullish_lev_flow_usd_m"] / 1e3
    b.bar(v.index, v.values, width=5, color=np.where(v > 0, GREEN, RED), alpha=0.45, label="net bullish lev. ETF flow ($bn/wk)")
    b.set_ylabel("net bullish lev. ETF flow, $bn / week")
    b.spines[["top"]].set_visible(False)
    c = pd.concat([P["S1"], v.rename("flow")], axis=1, join="inner").dropna()
    neg = c[c["S1"] < 0]
    ax.set_title(f"2026: in the {len(neg)} weeks when AAII sentiment was weaker than returns implied, net bullish leveraged-ETF flow was "
                 f"positive in {int((neg['flow'] > 0).sum())} (descriptive)", fontsize=9.5)
    h1_, l1 = ax.get_legend_handles_labels()
    h2_, l2 = b.get_legend_handles_labels()
    ax.legend(h1_ + h2_, l1 + l2, frameon=False, fontsize=7.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(OUT / "aaii_vs_flows.png", dpi=150)
    plt.close(fig)
    return dict(neg_weeks=len(neg), neg_weeks_flow_pos=int((neg["flow"] > 0).sum()))


def run(h1, h2, h3, desc):
    timeline(desc, h2)
    lev_shares(desc)
    episodes_bars(h1)
    crosscorr(h2)
    rebalance(h3)
    return aaii_flows(desc)
