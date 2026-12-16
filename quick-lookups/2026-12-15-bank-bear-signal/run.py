"""Bank bear market vs S&P 500 downside. See PREREG.md (locked 2026-12-15).

Run from this folder:  python3 run.py
Fetches Yahoo ^BKX, ^GSPC and KBE daily closes (cached in data/raw/, not committed),
writes small CSVs to data/, tables and charts to outputs/. Seed 7, 5,000 placebo draws.
Step 1 lists every episode (outputs/episodes.csv) before any forward return is computed.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from scipy import stats
from statsmodels.stats.multitest import multipletests

HERE = Path(__file__).parent
RAW, DATA, OUT = HERE / "data" / "raw", HERE / "data", HERE / "outputs"
for d in (RAW, DATA, OUT):
    d.mkdir(parents=True, exist_ok=True)

SEED, N_DRAWS = 7, 5_000
LB = 252                      # drawdown lookback
SPX_BEAR = -0.20              # S&P must be above this (less than 20% off) at episode start
REARM_DD, REARM_DAYS = -0.10, 126
HORIZONS = (21, 63, 126)
O2_DROP = 0.10
O3_H = 252
Q_BH = 0.10


# ------------------------------------------------------------------ data
def fetch(symbol: str) -> pd.Series:
    cache = RAW / f"yahoo_{symbol.replace('^', '_')}.json"
    if not cache.exists():
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
        params = {"period1": 0, "period2": int(time.time()), "interval": "1d"}
        for attempt in range(5):
            r = requests.get(url, params=params, headers={"User-Agent": "Mozilla/5.0 (research)"}, timeout=60)
            if r.status_code == 200:
                cache.write_text(r.text)
                break
            time.sleep(2 ** attempt)
        else:
            raise RuntimeError(f"Yahoo fetch failed for {symbol}: {r.status_code}")
    res = json.loads(cache.read_text())["chart"]["result"][0]
    idx = pd.to_datetime(res["timestamp"], unit="s", utc=True).tz_convert("America/New_York")
    s = pd.Series(res["indicators"]["quote"][0]["close"], index=idx.tz_localize(None).normalize(),
                  name=symbol, dtype=float).dropna()
    s = s[s > 0]
    return s[~s.index.duplicated(keep="last")].sort_index()


def drawdown(s: pd.Series) -> pd.Series:
    return s / s.rolling(LB, min_periods=LB).max() - 1


# ------------------------------------------------------------------ step 1: episodes
def find_episodes(bank_dd: pd.Series, spx_dd: pd.Series, thr: float, start=None) -> pd.DataFrame:
    """Episode starts under the PREREG rule. bank_dd/spx_dd share one index, no NaNs."""
    idx = bank_dd.index
    b, s = bank_dd.values, spx_dd.values
    rows, armed, last_i, seen_rearm = [], True, None, False
    for i in range(len(idx)):
        if last_i is not None and not armed:
            if b[i] >= REARM_DD:
                seen_rearm = True
            if seen_rearm or i - last_i >= REARM_DAYS:
                armed = True
        if start is not None and idx[i] < pd.Timestamp(start):
            continue
        if armed and b[i] <= -thr and s[i] > SPX_BEAR:
            rows.append({"start": idx[i].date(), "i": i, "bank_dd": b[i], "spx_dd": s[i]})
            armed, last_i, seen_rearm = False, i, False
    ep = pd.DataFrame(rows)
    if len(ep):
        lens = []
        for i in ep["i"]:
            later = np.where(b[i + 1:] >= REARM_DD)[0]
            lens.append(int(later[0] + 1) if len(later) else np.nan)
        ep["bear_len_days"] = lens
        ep["bear_len_censored"] = ep["bear_len_days"].isna()
    return ep


# ------------------------------------------------------------------ step 2: outcomes
def outcomes(spx: pd.Series, spx_dd: pd.Series, pos: np.ndarray) -> pd.DataFrame:
    c, d = spx.values, spx_dd.values
    n = len(c)
    out = {}
    for h in HORIZONS:
        ok = pos + h < n
        r = np.full(len(pos), np.nan)
        o2 = np.full(len(pos), np.nan)
        r[ok] = c[pos[ok] + h] / c[pos[ok]] - 1
        # min close over t+1..t+h via a reversed rolling min
        fwd_min = pd.Series(c[::-1]).rolling(h, min_periods=h).min().values[::-1]
        # fwd_min[j] = min(c[j..j+h-1]); we need min(c[t+1..t+h]) = fwd_min[t+1]
        idx1 = pos[ok] + 1
        o2[ok] = (fwd_min[idx1] <= (1 - O2_DROP) * c[pos[ok]]).astype(float)
        out[f"o1_{h}"], out[f"o2_{h}"] = r, o2
    ok3 = pos + O3_H < n
    o3 = np.full(len(pos), np.nan)
    fwd_dmin = pd.Series(d[::-1]).rolling(O3_H, min_periods=O3_H).min().values[::-1]
    o3[ok3] = (fwd_dmin[pos[ok3] + 1] <= SPX_BEAR).astype(float)
    out["o3_252"] = o3
    return pd.DataFrame(out)


def beta90(k: int, n: int):
    a, b = 1 + k, 1 + n - k
    return stats.beta.ppf(0.05, a, b), stats.beta.ppf(0.95, a, b), a / (a + b)


def run_rule(label, bank, spx, thr, start=None, rng=None, family="robustness"):
    """Episodes, outcomes and the six placebo tests for one rule."""
    common = bank.index.intersection(spx.index)
    bank, spx = bank.loc[common], spx.loc[common]
    bdd, sdd = drawdown(bank), drawdown(spx)
    valid = bdd.notna() & sdd.notna()
    bank, spx, bdd, sdd = bank[valid], spx[valid], bdd[valid], sdd[valid]
    ep = find_episodes(bdd, sdd, thr, start)
    eps_out = ep.copy()
    eps_out.insert(0, "rule", label)
    pos_all = np.arange(len(spx))
    allo = outcomes(spx, sdd, pos_all)
    allo.index = spx.index
    in_window = spx.index >= pd.Timestamp(start) if start else np.ones(len(spx), bool)
    matched = in_window & (sdd.values > SPX_BEAR) & (sdd.values <= 0) & (bdd.values > -thr)
    uncond = in_window
    rows = []
    epo = allo.iloc[ep["i"].values].reset_index(drop=True) if len(ep) else pd.DataFrame(columns=allo.columns)
    for h in HORIZONS:
        for fam in ("o1", "o2"):
            col = f"{fam}_{h}"
            e = epo[col].dropna().values if len(ep) else np.array([])
            pool = allo.loc[matched, col].dropna().values
            un = allo.loc[uncond, col].dropna().values
            n = len(e)
            row = {"id": f"{label}-{fam.upper()}-{h}", "rule": label, "family": family,
                   "outcome": fam.upper(), "horizon": h, "n_episodes": n,
                   "episode_stat": float(e.mean()) if n else np.nan,
                   "matched_stat": float(pool.mean()), "matched_n": len(pool),
                   "uncond_stat": float(un.mean()), "uncond_n": len(un)}
            if n == 0:
                row.update({"raw_p": np.nan, "note": "no episodes with full horizon"})
            else:
                draws = np.array([pool[rng.choice(len(pool), n, replace=False)].mean() for _ in range(N_DRAWS)])
                if fam == "o1":
                    row["raw_p"] = float(np.mean(draws <= e.mean()))
                else:
                    k = int(e.sum())
                    lo, hi, pm = beta90(k, n)
                    row.update({"raw_p": float(np.mean(draws >= e.mean())), "k": k,
                                "ci90_lo": lo, "ci90_hi": hi, "post_mean": pm})
                row["note"] = ""
            rows.append(row)
    # O3 descriptive
    e3 = epo["o3_252"].dropna().values if len(ep) else np.array([])
    o3 = {"n": len(e3), "k": int(e3.sum()) if len(e3) else 0,
          "matched": float(allo.loc[matched, "o3_252"].dropna().mean()),
          "uncond": float(allo.loc[uncond, "o3_252"].dropna().mean())}
    if len(e3):
        o3["ci90_lo"], o3["ci90_hi"], o3["post_mean"] = beta90(o3["k"], o3["n"])
    if len(ep):
        epo.index = ep.index
        eps_out = pd.concat([eps_out, epo], axis=1)
    return {"episodes": eps_out, "tests": rows, "o3": o3, "bdd": bdd, "sdd": sdd,
            "bank": bank, "spx": spx, "matched": matched, "allo": allo}


def main():
    rng = np.random.default_rng(SEED)
    bkx, gspc = fetch("^BKX"), fetch("^GSPC")
    try:
        kbe = fetch("KBE")
    except Exception as exc:  # logged, robustness line marked unavailable
        kbe, kbe_err = None, str(exc)
    stamp = {"BKX": [str(bkx.index[0].date()), str(bkx.index[-1].date()), len(bkx)],
             "GSPC": [str(gspc.index[0].date()), str(gspc.index[-1].date()), len(gspc)]}
    if kbe is not None:
        stamp["KBE"] = [str(kbe.index[0].date()), str(kbe.index[-1].date()), len(kbe)]
    common = bkx.index.intersection(gspc.index)
    pd.DataFrame({"bkx": bkx.loc[common], "gspc": gspc.loc[common]}).to_csv(DATA / "bkx_gspc_close.csv")
    if kbe is not None:
        kbe.to_csv(DATA / "kbe_close.csv", header=["close"])

    # ---- step 1: primary episode list, written before outcomes are used
    common_b, common_s = bkx.loc[common], gspc.loc[common]
    bdd, sdd = drawdown(common_b), drawdown(common_s)
    v = bdd.notna() & sdd.notna()
    ep_list = find_episodes(bdd[v], sdd[v], 0.20)
    ep_list[["start", "bank_dd", "spx_dd", "bear_len_days", "bear_len_censored"]].to_csv(
        OUT / "episodes.csv", index=False)
    print("EPISODES (primary rule, listed before outcomes):")
    print(ep_list[["start", "bank_dd", "spx_dd"]].round(4).to_string(index=False))
    sample_start = str(bdd[v].index[0].date())

    # ---- step 2: outcomes and tests
    rules = [("P20", bkx, 0.20, None, "primary"), ("R15", bkx, 0.15, None, "robustness"),
             ("R25", bkx, 0.25, None, "robustness")]
    if kbe is not None:
        rules.append(("RKBE", kbe, 0.20, None, "robustness"))
    rules.append(("R2000", bkx, 0.20, "2000-01-01", "robustness"))
    res = {}
    for label, bank, thr, start, fam in rules:
        res[label] = run_rule(label, bank, gspc, thr, start, rng, fam)
    T = pd.DataFrame([r for lab in res for r in res[lab]["tests"]])
    if kbe is None:
        for h in HORIZONS:
            for fam in ("O1", "O2"):
                T.loc[len(T)] = {"id": f"RKBE-{fam}-{h}", "rule": "RKBE", "family": "robustness",
                                 "outcome": fam, "horizon": h, "raw_p": np.nan, "note": f"KBE unavailable: {kbe_err}"}
    ok = T["raw_p"].notna()
    T["bh_p"] = np.nan
    T.loc[ok, "bh_p"] = multipletests(T.loc[ok, "raw_p"].values, method="fdr_bh")[1]
    T["bh_reject_q10"] = T["bh_p"] < Q_BH
    T.to_csv(OUT / "trials.csv", index=False)

    # ---- verdict (primary, raw p)
    P = res["P20"]
    pt = T[T.rule == "P20"].set_index("id")
    n126 = int(pt.loc["P20-O1-126", "n_episodes"])
    o2 = pt.loc["P20-O2-126"]
    o2_above = bool(o2["ci90_lo"] > o2["matched_stat"])
    o2_contains = bool(o2["ci90_lo"] <= o2["matched_stat"] <= o2["ci90_hi"])
    o1_126_below = bool(pt.loc["P20-O1-126", "episode_stat"] < pt.loc["P20-O1-126", "matched_stat"]
                        and pt.loc["P20-O1-126", "raw_p"] < 0.05)
    o1_all_gt20 = bool(all(pt.loc[f"P20-O1-{h}", "raw_p"] > 0.20 for h in HORIZONS))
    if n126 < 8:
        verdict = "INCONCLUSIVE"
    elif o1_126_below and o2_above:
        verdict = "SUPPORTED"
    elif o1_all_gt20 and o2_contains:
        verdict = "KILLED"
    else:
        verdict = "WEAK"

    # ---- episode table with outcomes
    E = pd.concat([res[l]["episodes"] for l in res], ignore_index=True)
    E.drop(columns=["i"], errors="ignore").to_csv(OUT / "episodes_all_rules.csv", index=False)
    pe = res["P20"]["episodes"].drop(columns=["i", "rule"])
    pe.to_csv(DATA / "episodes_primary_outcomes.csv", index=False)

    # ---- current case
    bdd_p, sdd_p = P["bdd"], P["sdd"]
    last = bdd_p.index[-1]
    live = None
    eps = P["episodes"]
    if len(eps):
        lst = eps.iloc[-1]
        after = bdd_p.values[int(lst["i"]) + 1:]
        if not (after >= REARM_DD).any():
            live = {"start": str(lst["start"]), "bank_dd_at_start": float(lst["bank_dd"]),
                    "spx_dd_at_start": float(lst["spx_dd"]),
                    "days_since_start": int(len(bdd_p) - 1 - int(lst["i"]))}

    def profile(close: pd.Series, dd: pd.Series):
        w = close.iloc[-LB:]
        hi_date = w.idxmax()
        days = int(len(w) - 1 - w.index.get_loc(hi_date))
        r = close.pct_change().iloc[-21:]
        return {"last_date": str(close.index[-1].date()), "last_close": float(close.iloc[-1]),
                "dd_252": float(dd.iloc[-1]), "high_252": float(w.max()), "high_date": str(hi_date.date()),
                "days_since_high": days, "speed_pct_per_day": float(dd.iloc[-1] / days * 100) if days else None,
                "vol21_ann": float(r.std() * np.sqrt(252))}

    summer = P["bank"].loc["2026-06-01":"2026-08-31"]
    summer_max = float(summer.max())
    claims = {
        "summer_high_dd": {"summer_max": summer_max, "summer_max_date": str(summer.idxmax().date()),
                           "last_vs_summer": float(P["bank"].iloc[-1] / summer_max - 1)},
        "episodes_since_1992": int((pd.to_datetime(eps["start"]) >= "1992-01-01").sum()) if len(eps) else 0,
        "median_bear_len_uncensored": float(eps["bear_len_days"].dropna().median()) if len(eps) else None,
        "n_censored": int(eps["bear_len_censored"].sum()) if len(eps) else 0,
    }
    current = {"bkx": profile(P["bank"], bdd_p), "gspc": profile(P["spx"], sdd_p),
               "live_episode": live, "claims": claims}

    summary = {"data": stamp, "sample_start_primary": sample_start, "verdict": verdict,
               "n_episodes": int(len(eps)), "n_126": n126,
               "verdict_inputs": {"o1_126_below_matched_p_lt_05": o1_126_below,
                                  "o2_ci_above_matched": o2_above, "o1_all_p_gt_20": o1_all_gt20,
                                  "o2_ci_contains_matched": o2_contains},
               "o3": {k: res[k]["o3"] for k in res}, "current": current,
               "trials": int(len(T)), "trials_with_p": int(ok.sum()),
               "bh_rejections_q10": T.loc[T.bh_reject_q10, "id"].tolist()}
    (OUT / "results.json").write_text(json.dumps(summary, indent=2, default=str))

    # ---- kill log
    if verdict == "KILLED":
        (OUT / "killed_hypotheses.md").write_text(
            "# Killed hypotheses\n\n| Claim | Rule | Number that killed it | Date |\n|---|---|---|---|\n"
            f"| Bank bear with S&P not in a bear predicts S&P downside | P20 primary | O1 placebo p "
            f"{', '.join(f'{pt.loc[f'P20-O1-{h}', 'raw_p']:.3f}' for h in HORIZONS)} (21/63/126d, all > 0.20); "
            f"O2 90% interval {o2['ci90_lo']:.3f}-{o2['ci90_hi']:.3f} contains matched {o2['matched_stat']:.3f} | 2026-12-15 |\n")

    charts(P, pt, eps, verdict)
    pd.set_option("display.width", 220)
    print(T[["id", "n_episodes", "episode_stat", "matched_stat", "uncond_stat", "raw_p", "bh_p"]]
          .round(4).to_string(index=False))
    print(json.dumps(summary, indent=2, default=str))


def charts(P, pt, eps, verdict):
    bdd, sdd = P["bdd"], P["sdd"]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(bdd.index, bdd * 100, color="#2a78d6", lw=0.8, label="KBW Bank Index (BKX)")
    ax.plot(sdd.index, sdd * 100, color="#0b0b0b", lw=0.8, label="S&P 500")
    for _, e in eps.iterrows():
        s = pd.Timestamp(e["start"])
        L = e["bear_len_days"] if pd.notna(e["bear_len_days"]) else len(bdd) - 1 - int(e["i"])
        end = bdd.index[min(int(e["i"]) + int(L), len(bdd) - 1)]
        ax.axvspan(s, end, color="#eb6834", alpha=0.18, lw=0)
    ax.axhline(-20, color="#b4b2aa", lw=0.8, ls="--")
    ax.set_ylabel("% below 252-day high")
    ax.legend(frameon=False, fontsize=8, loc="lower left")
    ax.set_title(f"Bank bears without an S&P bear: {len(eps)} episodes (shaded) since "
                 f"{bdd.index[0].year}", fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / "c1_drawdowns_episodes.png", dpi=150); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 4))
    x = np.arange(len(HORIZONS)); w = 0.27
    ep_v = [pt.loc[f"P20-O1-{h}", "episode_stat"] * 100 for h in HORIZONS]
    m_v = [pt.loc[f"P20-O1-{h}", "matched_stat"] * 100 for h in HORIZONS]
    u_v = [pt.loc[f"P20-O1-{h}", "uncond_stat"] * 100 for h in HORIZONS]
    ax.bar(x - w, ep_v, w, color="#eb6834", label="after episode starts")
    ax.bar(x, m_v, w, color="#2a78d6", label="matched days")
    ax.bar(x + w, u_v, w, color="#b4b2aa", label="all days")
    for i, h in enumerate(HORIZONS):
        ax.text(i - w, ep_v[i], f"p={pt.loc[f'P20-O1-{h}', 'raw_p']:.2f}", ha="center",
                va="bottom" if ep_v[i] >= 0 else "top", fontsize=7)
    ax.axhline(0, color="#0b0b0b", lw=0.6)
    ax.set_xticks(x, [f"{h} days" for h in HORIZONS]); ax.set_ylabel("mean S&P 500 return (%)")
    ax.legend(frameon=False, fontsize=8)
    lab = "below" if ep_v[-1] < m_v[-1] else "above"
    ax.set_title(f"S&P 500 after bank-bear episodes: 126-day mean {ep_v[-1]:.1f}% vs {m_v[-1]:.1f}% "
                 f"on matched days ({lab})", fontsize=9)
    fig.tight_layout(); fig.savefig(OUT / "c2_forward_returns.png", dpi=150); plt.close(fig)

    o2 = pt.loc["P20-O2-126"]
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.errorbar([o2["episode_stat"] * 100], [2], xerr=[[o2["episode_stat"] * 100 - o2["ci90_lo"] * 100],
                [o2["ci90_hi"] * 100 - o2["episode_stat"] * 100]], fmt="o", color="#eb6834", capsize=4)
    ax.plot([o2["matched_stat"] * 100], [1], "o", color="#2a78d6")
    ax.plot([o2["uncond_stat"] * 100], [0], "o", color="#b4b2aa")
    ax.set_yticks([0, 1, 2], ["all days", "matched days", f"episodes (n={int(o2['n_episodes'])}, 90% interval)"])
    ax.set_xlabel("share followed by a further 10%+ S&P fall within 126 days (%)")
    rel = "contains" if o2["ci90_lo"] <= o2["matched_stat"] <= o2["ci90_hi"] else (
        "lies above" if o2["ci90_lo"] > o2["matched_stat"] else "lies below")
    ax.set_title(f"Further 10% fall: {o2['episode_stat'] * 100:.0f}% after episodes; the 90% interval "
                 f"{rel} the matched {o2['matched_stat'] * 100:.0f}%", fontsize=9)
    ax.set_ylim(-0.6, 2.6)
    fig.tight_layout(); fig.savefig(OUT / "c3_o2_rate.png", dpi=150); plt.close(fig)

    t = eps.copy()
    cols = ["start", "bank_dd", "spx_dd", "o1_21", "o1_63", "o1_126", "o2_126", "o3_252", "bear_len_days"]
    t = t[[c for c in cols if c in t.columns]]
    lines = ["| Start | BKX dd | S&P dd | S&P 21d | S&P 63d | S&P 126d | Further 10% fall (126d) | S&P bear (252d) | Bank bear length (days) |",
             "|---|---|---|---|---|---|---|---|---|"]
    f = lambda v: "n/a" if pd.isna(v) else f"{v * 100:+.1f}%"
    yn = lambda v: "n/a" if pd.isna(v) else ("yes" if v else "no")
    for _, r in t.iterrows():
        lines.append(f"| {r['start']} | {r['bank_dd'] * 100:.1f}% | {r['spx_dd'] * 100:.1f}% | {f(r['o1_21'])} | "
                     f"{f(r['o1_63'])} | {f(r['o1_126'])} | {yn(r['o2_126'])} | {yn(r['o3_252'])} | "
                     f"{'censored' if pd.isna(r['bear_len_days']) else int(r['bear_len_days'])} |")
    (OUT / "c4_episode_table.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
