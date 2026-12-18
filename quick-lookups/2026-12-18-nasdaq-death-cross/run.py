"""Nasdaq death cross vs drawdown-matched days. See PREREG.md (locked 2026-12-17).

Run from the repo root or this folder:  python3 quick-lookups/2026-12-18-nasdaq-death-cross/run.py
Reads the committed CSVs in data/ (see data/SOURCES.md); no network access.
Reuses drawdown_pool, stratified_placebo_p and wilson from the bear-trap study
(studies/2026-11-testing-nasdaq-bear-trap/src/inference.py) and benjamini_hochberg
from core/stats/fdr.py. Seed 7, B = 5,000.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "studies" / "2026-11-testing-nasdaq-bear-trap"))
from core.stats.fdr import benjamini_hochberg  # noqa: E402
from src.inference import drawdown_pool, stratified_placebo_p, wilson  # noqa: E402

DATA, OUT = HERE / "data", HERE / "outputs"
OUT.mkdir(exist_ok=True)
SEED, B = 7, 5_000
HORIZONS = (21, 63, 126, 252)
TEST_H = (63, 126, 252)
LB = 252
EXCL = 21
BUCKETS = [("0-5%", -0.05, 0.0, False), ("5-10%", -0.10, -0.05, True), ("10-15%", -0.15, -0.10, True),
           ("15-20%", -0.20, -0.15, True), ("over 20%", -10.0, -0.20, True)]
LIVE = pd.Timestamp("2026-12-15")
INK, BLUE, ORANGE, GREY = "#0b0b0b", "#2a78d6", "#eb6834", "#b4b2aa"


def rd(name: str) -> pd.Series:
    s = pd.read_csv(DATA / name, index_col=0, parse_dates=True).iloc[:, 0].dropna()
    return s[~s.index.duplicated(keep="last")].sort_index().astype(float)


# ------------------------------------------------------------------ series
def load():
    fn, yn = rd("fred_nasdaq100.csv"), rd("yahoo_ndx.csv")
    comp, ycomp = rd("fred_nasdaqcom.csv"), rd("yahoo_ixic.csv")
    ff = rd("fred_fedfunds.csv")
    ndx = pd.concat([yn[:"2005-12-30"], fn["2006-01-02":]]).sort_index()
    return ndx, fn, yn, comp, ycomp, ff


def sma(c, n):
    return c.rolling(n, min_periods=n).mean()


def raw_crosses(c: pd.Series) -> pd.DatetimeIndex:
    s50, s200 = sma(c, 50), sma(c, 200)
    ok = s50.notna() & s200.notna() & s50.shift(1).notna() & s200.shift(1).notna()
    x = (s50 < s200) & (s50.shift(1) >= s200.shift(1)) & ok
    return c.index[x.values]


def counted(c: pd.Series, w: int) -> pd.DatetimeIndex:
    """Counted death crosses: >= w sessions since the previous counted one (a golden
    cross in between is implied by the definition of a cross)."""
    pos = {d: i for i, d in enumerate(c.index)}
    out, last = [], None
    for d in raw_crosses(c):
        if last is None or pos[d] - last >= w:
            out.append(d)
            last = pos[d]
    return pd.DatetimeIndex(out)


def fwd_table(c: pd.Series) -> pd.DataFrame:
    """Per day t: forward returns from entry close t+1, and further-downside outcomes."""
    C = c.to_numpy(float)
    n = len(C)
    out = pd.DataFrame(index=c.index)
    for h in HORIZONS:
        r = np.full(n, np.nan)
        r[: n - 1 - h] = C[1 + h:] / C[1: n - h] - 1
        out[f"r{h}"] = r
    e = np.arange(n) + 1  # entry index
    min63 = pd.Series(C[::-1]).rolling(63, min_periods=63).min().to_numpy()[::-1]   # min C[j..j+62]
    min126 = pd.Series(C[::-1]).rolling(126, min_periods=126).min().to_numpy()[::-1]
    f10, mdd = np.full(n, np.nan), np.full(n, np.nan)
    ok63 = e + 63 < n
    ok126 = e + 126 < n
    f10[ok63] = (min63[e[ok63] + 1] <= 0.9 * C[e[ok63]]).astype(float)
    mdd[ok126] = np.minimum(min126[e[ok126] + 1] / C[e[ok126]] - 1, 0.0)
    out["fall10_63"], out["maxdd_126"] = f10, mdd
    return out


def bucket_of(dd: float) -> str:
    for name, lo, hi, _ in BUCKETS:
        if (dd > lo and dd <= hi) if name != "0-5%" else dd > lo:
            return name
    return "over 20%"


def pools(c: pd.Series, fwd: pd.DataFrame) -> dict:
    """Pool day indices per bucket, via drawdown_pool, excluding +-21 sessions of any raw cross."""
    pos = pd.Series(np.arange(len(c)), index=c.index)
    excl = np.zeros(len(c), bool)
    for d in raw_crosses(c):
        i = pos[d]
        excl[max(0, i - EXCL): i + EXCL + 1] = True
    out = {}
    for name, lo, hi, _ in BUCKETS:
        lo_, hi_ = (lo, hi) if name != "0-5%" else (-0.05 + 1e-12, 0.0)
        p = drawdown_pool(c, horizons=(1,), lookback=LB, lo=lo_, hi=hi_)
        idx = pos[p.index].to_numpy()
        if name not in ("0-5%",):  # drawdown_pool is inclusive on both ends; make buckets disjoint (lo, hi]
            idx = idx[p["dd"].to_numpy() > lo]
        out[name] = fwd.iloc[[i for i in idx if not excl[i]]]
    return out


def event_frame(label, c, w, ff, fwd):
    dd = c / c.rolling(LB, min_periods=LB).max() - 1
    s50, s200 = sma(c, 50), sma(c, 200)
    rows = []
    for d in counted(c, w):
        i = c.index.get_loc(d)
        m = pd.Period(d, "M")
        f1, f7 = ff.get((m - 1).to_timestamp()), ff.get((m - 7).to_timestamp())
        hike = bool(f1 - f7 >= 0.25) if pd.notna(f1) and pd.notna(f7) else np.nan
        row = {"set": label, "date": d.date(), "close": c.iloc[i], "drawdown_252": dd.iloc[i],
               "bucket": bucket_of(dd.iloc[i]) if pd.notna(dd.iloc[i]) else None,
               "gap_50_200": s50.iloc[i] / s200.iloc[i] - 1,
               "slope200_20": s200.iloc[i] / s200.iloc[i - 20] - 1 if i >= 20 else np.nan,
               "ff_m1": f1, "ff_m7": f7, "hiking": hike, "live": d == LIVE}
        row.update(fwd.iloc[i].to_dict())
        rows.append(row)
    return pd.DataFrame(rows)


def two_sided(p_up: float) -> float:
    return float(min(1.0, 2 * min(p_up, 1 - p_up))) if pd.notna(p_up) else np.nan


def perm_p(a, b, rng):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) == 0 or len(b) == 0:
        return np.nan, np.nan
    obs = a.mean() - b.mean()
    allv = np.concatenate([a, b])
    d = np.empty(B)
    for k in range(B):
        rng.shuffle(allv)
        d[k] = allv[: len(a)].mean() - allv[len(a):].mean()
    return float(obs), float(min(1.0, (np.sum(np.abs(d) >= abs(obs)) + 1) / (B + 1)))


def beta90(k, n):
    return (float(stats.beta.ppf(0.05, 1 + k, 1 + n - k)), float(stats.beta.ppf(0.95, 1 + k, 1 + n - k))) if n else (np.nan, np.nan)


def main():
    ndx, fn, yn, comp, ycomp, ff = load()
    flags = {}
    # splice kill check on NDX raw cross dates
    both = pd.concat([fn, yn], axis=1, join="inner")
    bad = []
    for d in raw_crosses(ndx):
        if d in both.index:
            diff = abs(both.loc[d].iloc[0] / both.loc[d].iloc[1] - 1)
            if diff > 0.005:
                bad.append((str(d.date()), round(float(diff) * 100, 3)))
    if bad:
        ndx = yn.copy()
        flags["ndx_splice"] = {"kill_triggered": True, "dates": bad, "used": "Yahoo ^NDX for all dates"}
    else:
        flags["ndx_splice"] = {"kill_triggered": False, "used": "Yahoo ^NDX to 2005-12-30, FRED NASDAQ100 from 2006-01-02"}
    xc, xy = set(raw_crosses(comp)), set(raw_crosses(ycomp))
    flags["comp_cross_dates_fred_only"] = sorted(str(d.date()) for d in xc - xy)
    flags["comp_cross_dates_yahoo_only"] = sorted(str(d.date()) for d in xy - xc)

    series = {"NDX": ndx, "COMP": comp}
    fwds = {k: fwd_table(v) for k, v in series.items()}
    pls = {k: pools(v, fwds[k]) for k, v in series.items()}
    sets = [("NDX-21", "NDX", 21), ("NDX-0", "NDX", 0), ("COMP-21", "COMP", 21), ("COMP-0", "COMP", 0)]
    ev = {lab: event_frame(lab, series[ix], w, ff, fwds[ix]) for lab, ix, w in sets}
    pd.concat(ev.values(), ignore_index=True).to_csv(OUT / "events.csv", index=False)

    rng = np.random.default_rng(SEED)
    tests, pool_rows = [], []
    for lab, ix, w in sets:
        e = ev[lab][~ev[lab]["live"]]
        for h in HORIZONS:
            col = f"r{h}"
            eh = e.dropna(subset=[col, "bucket"])  # deviation D1: no 252-session drawdown -> not matchable
            by_ev = {b: eh.loc[eh["bucket"] == b, col].to_numpy() for b in eh["bucket"].unique()}
            by_pool = {b: pls[ix][b][col].dropna().to_numpy() for b in by_ev}
            wts = {b: len(v) for b, v in by_ev.items()}
            pool_mean = sum(wts[b] * by_pool[b].mean() for b in by_ev) / max(1, sum(wts.values()))
            pool_hit = sum(wts[b] * (by_pool[b] > 0).mean() for b in by_ev) / max(1, sum(wts.values()))
            k, n = int((eh[col] > 0).sum()), len(eh)
            row = {"set": lab, "horizon": h, "n_events": n, "event_mean": eh[col].mean(),
                   "event_median": eh[col].median(), "event_hit": k / n if n else np.nan,
                   "event_hit_wilson_lo": wilson(k, n)[0], "event_hit_wilson_hi": wilson(k, n)[1],
                   "pool_mean_bucket_weighted": pool_mean, "pool_hit_bucket_weighted": pool_hit,
                   "pool_days": int(sum(len(by_pool[b]) for b in by_ev)),
                   "uncond_mean": float(fwds[ix][col].mean()), "uncond_hit": float((fwds[ix][col].dropna() > 0).mean())}
            pool_rows.append(row)
            if h in TEST_H:
                p_up = stratified_placebo_p(by_ev, by_pool, B=B, seed=SEED)
                tests.append({"id": f"P2-{lab}-{h}", "prediction": "P2", "set": lab, "horizon": h, "n": n,
                              "effect": eh[col].mean() - pool_mean, "p_up_one_sided": p_up,
                              "raw_p": two_sided(p_up)})
        # secondary further-downside line (not tested)
        for col in ("fall10_63", "maxdd_126"):
            eh = e.dropna(subset=[col, "bucket"])
            wts = eh["bucket"].value_counts().to_dict()
            pm = sum(wts[b] * pls[ix][b][col].dropna().mean() for b in wts) / max(1, sum(wts.values()))
            row = {"set": lab, "horizon": col, "n_events": len(eh), "event_mean": eh[col].mean(),
                   "pool_mean_bucket_weighted": pm,
                   "uncond_mean": float(fwds[ix][col].mean())}
            if col == "fall10_63":
                k = int(eh[col].sum())
                row["event_hit"] = k / len(eh) if len(eh) else np.nan
                row["event_hit_wilson_lo"], row["event_hit_wilson_hi"] = beta90(k, len(eh))
            pool_rows.append(row)
        # P3 and P4 on 126-session returns
        e126 = e.dropna(subset=["r126"])
        rising = e126[e126["slope200_20"] > 0]["r126"]
        falling = e126[e126["slope200_20"] <= 0]["r126"]
        diff, p = perm_p(rising, falling, rng)
        tests.append({"id": f"P3-{lab}", "prediction": "P3", "set": lab, "horizon": 126, "n": len(e126),
                      "effect": diff, "raw_p": p, "n_a": len(rising), "n_b": len(falling),
                      "mean_a": rising.mean(), "mean_b": falling.mean(),
                      "hit_a_beta90": beta90(int((rising > 0).sum()), len(rising)),
                      "hit_b_beta90": beta90(int((falling > 0).sum()), len(falling)),
                      "hit_a": (rising > 0).mean() if len(rising) else np.nan,
                      "hit_b": (falling > 0).mean() if len(falling) else np.nan})
        hk = e126[e126["hiking"] == True]  # noqa: E712
        nh = e126[e126["hiking"] == False]  # noqa: E712
        diff, p = perm_p(hk["r126"], nh["r126"], rng)
        tests.append({"id": f"P4-{lab}", "prediction": "P4", "set": lab, "horizon": 126, "n": len(e126),
                      "effect": diff, "raw_p": p, "n_a": len(hk), "n_b": len(nh),
                      "mean_a": hk["r126"].mean(), "mean_b": nh["r126"].mean(),
                      "maxdd_a": hk["maxdd_126"].mean(), "maxdd_b": nh["maxdd_126"].mean(),
                      "hit_a_beta90": beta90(int((hk["r126"] > 0).sum()), len(hk)),
                      "hit_b_beta90": beta90(int((nh["r126"] > 0).sum()), len(nh)),
                      "hit_a": (hk["r126"] > 0).mean() if len(hk) else np.nan,
                      "hit_b": (nh["r126"] > 0).mean() if len(nh) else np.nan})

    T = pd.DataFrame(tests).set_index("id")
    for g in ("a", "b"):
        col = f"hit_{g}_beta90"
        T[f"hit_{g}_lo"] = T[col].map(lambda v: v[0] if isinstance(v, tuple) else np.nan)
        T[f"hit_{g}_hi"] = T[col].map(lambda v: v[1] if isinstance(v, tuple) else np.nan)
    T = T.drop(columns=["hit_a_beta90", "hit_b_beta90"])
    bh = benjamini_hochberg(T["raw_p"], q=0.10)
    T["bh_p"], T["significant_q10"] = bh["bh_p"], bh["reject_q"].fillna(False).astype(bool)
    T["label"] = ""
    prim = T[(T.prediction == "P2") & (T.set == "NDX-21")]
    p2 = "CONTRADICTED" if prim["significant_q10"].any() else "SUPPORTED"
    T.loc[prim.index, "label"] = p2
    n_prim = int(ev["NDX-21"][~ev["NDX-21"]["live"]]["r126"].notna().sum())
    for pr, exp_sign in (("P3", 1), ("P4", -1)):
        for i in T[T.prediction == pr].index:
            if n_prim < 10:
                T.loc[i, "label"] = "DESCRIPTIVE (n < 10)"
            else:
                eff = T.loc[i, "effect"]
                T.loc[i, "label"] = ("direction as expected" if np.sign(eff) == exp_sign else "direction opposite") + \
                    ("; significant" if T.loc[i, "significant_q10"] else "; not significant")
    T.to_csv(OUT / "tests.csv")
    PS = pd.DataFrame(pool_rows)
    PS.to_csv(OUT / "pool_summary.csv", index=False)

    # P1 counts (live cross excluded)
    def cnt(lab, start, end):
        e = ev[lab]
        d = pd.to_datetime(e["date"])
        return int(((d >= start) & (d <= end) & (~e["live"])).sum())
    p1 = {
        "TheStreet 22 Composite 1971-2022": {"published": 22, "W0": cnt("COMP-0", "1971-01-01", "2022-12-31"),
                                             "W21": cnt("COMP-21", "1971-01-01", "2022-12-31")},
        "Lucas Costa 24 NDX since 1986": {"published": 24, "W0": cnt("NDX-0", "1986-01-01", "2026-12-31"),
                                          "W21": cnt("NDX-21", "1986-01-01", "2026-12-31")},
        "AEY 25 NDX since 1986": {"published": 25, "W0": cnt("NDX-0", "1986-01-01", "2026-12-31"),
                                  "W21": cnt("NDX-21", "1986-01-01", "2026-12-31")},
        "Kev 13 NDX since 2006": {"published": 13, "W0": cnt("NDX-0", "2006-01-01", "2026-12-31"),
                                  "W21": cnt("NDX-21", "2006-01-01", "2026-12-31")},
    }
    for v in p1.values():
        v["within_2"] = {k: abs(v[k] - v["published"]) <= 2 for k in ("W0", "W21")}

    # P5 live cross
    E = ev["NDX-21"]
    live = E[E["live"]].iloc[0].to_dict() if E["live"].any() else None
    hist = E[~E["live"]].dropna(subset=["drawdown_252", "slope200_20", "hiking"]).copy()
    analogues = []
    if live is not None:
        feats = ["drawdown_252", "slope200_20", "hiking"]
        X = hist[feats].astype(float)
        mu, sd = X.mean(), X.std(ddof=0).replace(0, 1)
        lv = pd.Series({f: float(live[f]) for f in feats})
        dist = (((X - mu) / sd - (lv - mu) / sd) ** 2).sum(axis=1) ** 0.5
        hist["distance"] = dist
        analogues = hist.nsmallest(3, "distance")[["date", "drawdown_252", "slope200_20", "hiking", "r21", "r63",
                                                   "r126", "r252", "maxdd_126", "distance"]].to_dict("records")
        gaps = E["gap_50_200"].abs()
        live["gap_rank_abs_desc"] = int((gaps > abs(live["gap_50_200"])).sum() + 1)
        live["n_gap_ranked"] = int(len(gaps))
    # re-check dates: 21/63/126 sessions after entry (close 2026-12-16), NYSE holidays
    hol = pd.to_datetime(["2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31",
                          "2027-06-18", "2027-07-05"])
    cal = pd.bdate_range("2026-12-17", "2027-08-31")
    cal = cal[~cal.isin(hol)]
    rechecks = {f"{h} sessions": str(cal[h - 1].date()) for h in (21, 63, 126)}

    summary = {"flags": flags, "p2_label": p2, "n_primary_126": n_prim,
               "event_counts": {lab: {"all_incl_live": int(len(ev[lab])), "with_r252": int(ev[lab]["r252"].notna().sum())}
                                for lab in ev},
               "p1": p1, "live": live, "analogues": analogues, "rechecks": rechecks,
               "data_end": {"NDX": str(ndx.index[-1].date()), "COMP": str(comp.index[-1].date())}}
    (OUT / "results.json").write_text(json.dumps(summary, indent=2, default=str))
    charts(ndx, ev, PS, T, pls, analogues)
    pd.set_option("display.width", 250)
    print(T[["n", "effect", "raw_p", "bh_p", "significant_q10", "label"]].round(4).to_string())
    print(json.dumps(summary, indent=2, default=str))


# ------------------------------------------------------------------ charts (chart-pack: PNG + SVG + CSV)
def save(fig, name, df):
    fig.savefig(OUT / f"{name}.png", dpi=150)
    fig.savefig(OUT / f"{name}.svg")
    df.to_csv(OUT / f"{name}.csv", index=False)
    plt.close(fig)


def charts(ndx, ev, PS, T, pls, analogues):
    E = ev["NDX-21"]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(ndx.index, ndx.values, color=INK, lw=0.7)
    ax.set_yscale("log")
    d = pd.to_datetime(E["date"])
    ax.scatter(d, E["close"], color=ORANGE, s=18, zorder=3, label="death cross (NDX-21)")
    ax.set_title(f"NDX death crosses since 1986: {len(E) - int(E['live'].sum())} counted events plus the live 15 Dec 2026 cross",
                 fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    ax.set_ylabel("NDX close (log scale)")
    fig.tight_layout()
    save(fig, "chart1_ndx_crosses", E[["date", "close", "drawdown_252", "slope200_20", "hiking", "live"]])

    p = PS[(PS.set == "NDX-21") & PS.horizon.isin(HORIZONS)].copy()
    fig, ax = plt.subplots(figsize=(8, 4))
    x = np.arange(len(HORIZONS)); w = 0.27
    ax.bar(x - w, p["event_mean"] * 100, w, color=ORANGE, label="after cross")
    ax.bar(x, p["pool_mean_bucket_weighted"] * 100, w, color=BLUE, label="drawdown-matched days")
    ax.bar(x + w, p["uncond_mean"] * 100, w, color=GREY, label="any day")
    for i, h in enumerate(HORIZONS):
        if h in TEST_H:
            r = T.loc[f"P2-NDX-21-{h}"]
            ax.text(i - w, p["event_mean"].iloc[i] * 100, f"BH p {r['bh_p']:.2f}", ha="center", va="bottom", fontsize=7)
    ax.set_xticks(x, [f"{h} sessions" for h in HORIZONS]); ax.set_ylabel("mean NDX return (%)")
    ax.axhline(0, color=INK, lw=0.6); ax.legend(frameon=False, fontsize=8)
    lab = T.loc["P2-NDX-21-252"]
    ax.set_title(f"NDX after death crosses vs drawdown-matched days: 252-session gap {lab['effect'] * 100:+.1f} pts "
                 f"(BH p {lab['bh_p']:.2f})", fontsize=9)
    fig.tight_layout()
    save(fig, "chart2_forward_vs_pool", p[["horizon", "n_events", "event_mean", "pool_mean_bucket_weighted", "uncond_mean"]])

    rows = []
    for pr, la, lb in (("P3", "rising 200d", "falling 200d"), ("P4", "hiking cycle", "no hiking")):
        r = T.loc[f"{pr}-NDX-21"]
        rows += [{"prediction": pr, "group": la, "n": r["n_a"], "mean_r126": r["mean_a"], "hit": r["hit_a"],
                  "hit_lo": r["hit_a_lo"], "hit_hi": r["hit_a_hi"]},
                 {"prediction": pr, "group": lb, "n": r["n_b"], "mean_r126": r["mean_b"], "hit": r["hit_b"],
                  "hit_lo": r["hit_b_lo"], "hit_hi": r["hit_b_hi"]}]
    df = pd.DataFrame(rows)
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8))
    for ax, pr in zip(axs, ("P3", "P4")):
        s = df[df.prediction == pr]
        ax.bar(s["group"], s["hit"] * 100, color=[ORANGE, BLUE],
               yerr=[(s["hit"] - s["hit_lo"]) * 100, (s["hit_hi"] - s["hit"]) * 100], capsize=4)
        for i, (_, r) in enumerate(s.iterrows()):
            ax.text(i, 3, f"n={int(r['n'])}\nmean {r['mean_r126'] * 100:+.1f}%", ha="center", fontsize=7, color="white")
        ax.set_ylim(0, 100); ax.set_ylabel("share up after 126 sessions (%)")
        ax.set_title(f"{pr}: BH p {T.loc[f'{pr}-NDX-21', 'bh_p']:.2f}", fontsize=9)
    fig.suptitle("Rising vs falling 200-day, hiking vs not: wide intervals, small groups (NDX-21)", fontsize=10)
    fig.tight_layout()
    save(fig, "chart3_p3_p4_splits", df)

    fig, ax = plt.subplots(figsize=(8, 4))
    rows = []
    i0 = ndx.index.get_loc(LIVE)
    live_path = ndx.iloc[i0 + 1:] / ndx.iloc[i0 + 1] - 1
    ax.plot(np.arange(len(live_path)), live_path * 100, color=ORANGE, lw=2, label="Dec 2026 (live)")
    for a in analogues:
        j = ndx.index.get_loc(pd.Timestamp(a["date"]))
        path = ndx.iloc[j + 1: j + 1 + 253] / ndx.iloc[j + 1] - 1
        ax.plot(np.arange(len(path)), path * 100, lw=1, label=f"{a['date']}")
        rows += [{"analogue": str(a["date"]), "session": k, "ret": v} for k, v in enumerate(path.values)]
    rows += [{"analogue": "2026-12-15 live", "session": k, "ret": v} for k, v in enumerate(live_path.values)]
    ax.axhline(0, color=INK, lw=0.6)
    ax.set_xlabel("sessions after entry"); ax.set_ylabel("NDX return from entry (%)")
    ax.legend(frameon=False, fontsize=8)
    ax.set_title("Live cross vs its three nearest past crosses (n = 3, anecdote)", fontsize=10)
    fig.tight_layout()
    save(fig, "chart4_live_vs_analogues", pd.DataFrame(rows))


if __name__ == "__main__":
    main()
