"""Stage 2 analysis, written and locked in Stage 1. Refuses to run without --stage2 and a valid lock.

    python -m src.analysis --stage2

Writes outputs/: capex_events.csv, tests_run.csv, results.json, loso_h1.csv, path.csv.
Mode is read from config/mode.yaml, which is set by the Stage 1 gates.
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd
import yaml
from scipy import optimize, stats

from .config import (AI_BASKET, AVGO_ONLY, B, DATA, HYPOTHESES, OUT, OUTCOMES, SEED, STUDY)
from .events import load_events, regression_sample
from .inference import WCR, romano_wolf
from .prices import PriceStore, abnormal, fit_window, spread
from .stability import enough, one_test, stability, year_dummies
from .verdict import LEDGER_VALUE, verdict

BASKET = (AI_BASKET, ("SPY",))


def student_t_fit(y, d, w):
    """R8, Student-t refit: weighted Student-t regression by maximum likelihood; returns b, se, dof and tail weights."""
    s = 1 / np.sqrt(np.asarray(w) / np.mean(w))

    def nll(th):
        a, b, ls, ln = th
        nu = 2 + np.exp(np.clip(ln, -6, 6))
        return -np.sum(stats.t.logpdf((y - a - b * d) / (s * np.exp(ls)), nu) - np.log(s) - ls)
    b0 = y[d == 1].mean() - y[d == 0].mean()
    best = min((optimize.minimize(nll, [y[d == 0].mean(), b0, np.log(y.std()), g], method="Nelder-Mead",
                                  options={"maxiter": 20000, "xatol": 1e-7, "fatol": 1e-9}) for g in (0.0, 2.0, 4.0)),
               key=lambda r: r.fun)
    a, b, ls, ln = best.x
    nu = 2 + np.exp(np.clip(ln, -6, 6))
    z2 = ((y - a - b * d) / (s * np.exp(ls))) ** 2
    tw = (nu + 1) / (nu + z2)
    X = np.column_stack([np.ones(len(y)), d])
    info = X.T @ (X / (s * np.exp(ls))[:, None] ** 2) * (nu + 1) / (nu + 3)
    return float(b), float(np.sqrt(np.linalg.inv(info)[1, 1])), float(nu), tw


def permutation_p(y, d, w, year, b=B, seed=SEED):
    """R5: RAISE reshuffled within calendar year; two-sided p on the weighted estimate."""
    rng = np.random.default_rng(seed)
    w = np.asarray(w, float) / np.sum(w)

    def est(D):
        m = D @ w
        c = (D - m[:, None]) * w
        return (c @ y) / np.einsum("ij,ij->i", c, D)
    P = np.tile(d.astype(float), (b, 1))
    for yr in np.unique(year):
        ix = np.flatnonzero(year == yr)
        P[:, ix] = rng.permuted(P[:, ix], axis=1)
    obs = abs(est(d[None, :].astype(float))[0])
    return float((1 + np.sum(np.abs(est(P)) >= obs - 1e-12)) / (b + 1))


def read_mode() -> str:
    return yaml.safe_load((STUDY / "config" / "mode.yaml").read_text())["mode"]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage2", action="store_true")
    a = ap.parse_args(argv)
    ev_all = load_events()
    rel = pd.read_csv(DATA / "releases.csv")
    store = PriceStore(pd.to_datetime(rel["report_date"]).unique(), stage2=a.stage2)
    if not store.unlocked:
        raise SystemExit("Stage 2 is locked: needs --stage2 and a valid PREREG.md lock")
    mode = read_mode()
    legsets = dict(OUTCOMES) | {"AVGO_MEM": AVGO_ONLY}
    rows = []
    for _, e in ev_all.iterrows():
        t = e["event_date"]
        r1 = store.returns([store.shift(t, 1)])
        row = e.to_dict()
        for k, legs in legsets.items():
            f = fit_window(store, t, legs)
            row |= {k: abnormal(store, t, 1, legs, f), k + "_var": f["var"], k + "_ndays": f["n"],
                    k + "_raw": float(spread(r1, legs)[0])}
        rb = store._ret.iloc[store.window(t)]
        row |= {"M1": float(spread(r1, BASKET)[0]), "M1_var": float(np.var(spread(rb, BASKET), ddof=1))}
        rows.append(row)
    E = pd.DataFrame(rows)
    OUT.mkdir(exist_ok=True)
    E.to_csv(OUT / "capex_events.csv", index=False)
    S = regression_sample(E)
    d, seas, yr = S["RAISE"].to_numpy(), S["season"].to_numpy(), S["event_date"].dt.year.to_numpy()
    led, res = [], {"mode": mode}

    def log(tid, hyp, desc, r, fam):
        led.append({"test_id": tid, "hypothesis": hyp, "description": desc, "status": "run" if np.isfinite(r["p"]) else "no p-value",
                    "raw_p": r["p"], "bh_p": np.nan, "rw_p": np.nan, "effect": r["b"], "n": r["n"], "notes": r.get("note", ""),
                    "raw_p_num": r["p"], "family": fam, **{k: r.get(k) for k in ("lo", "hi", "n_raise", "n_nochange", "seasons", "max_weight")}})
        return r

    fam = {}
    for h, k in HYPOTHESES.items():
        r = log(h, h, f"b in {k}", one_test(S[k], d, seas, 1 / S[k + "_var"].to_numpy()), "confirmatory")
        fam[h] = r
    rw = dict.fromkeys(fam, 1.0)
    if enough(d):    # same season draws for all three tests: same clusters, same seed
        rw = romano_wolf({h: WCR(d, seas, 1 / S[k + "_var"].to_numpy()).tstats(S[k]) for h, k in HYPOTHESES.items()})
    for h, k in HYPOTHESES.items():
        r = fam[h]
        checks, det = stability(S[k], d, seas, 1 / S[k + "_var"].to_numpy(), S["clash_a"], yr, detail=True)
        v = verdict(mode, r["b"], r["p"], rw[h], all(checks))
        res[h] = r | {"outcome": k, "rw_p": float(rw[h]), "stability": checks, "verdict": v, "ledger_value": LEDGER_VALUE[v],
                      "influential_date": str(S["event_date"].iloc[det["influential_index"]].date()),
                      "p_without_influential": det["p_without_influential"], "b_without_clash_a": det["b_without_clash_a"],
                      "b_year_fe": det["b_year_fe"], "p_year_fe": det["p_year_fe"]}
        led[list(HYPOTHESES).index(h)]["rw_p"] = float(rw[h])
        log(f"{h}-S2", h, "stability: most influential date dropped", {"b": np.nan, "p": det["p_without_influential"], "n": r["n"] - 1}, "stability")
        log(f"{h}-S4", h, "stability: calendar-year fixed effects", {"b": det["b_year_fe"], "p": det["p_year_fe"], "n": r["n"]}, "stability")
        if h == "H1":
            pd.Series(det["loso"], name="b").rename_axis("season_dropped").to_csv(OUT / "loso_h1.csv")
    res["M1"] = log("M1", "M1", "AI basket minus SPY", one_test(S["M1"], d, seas, 1 / S["M1_var"].to_numpy()), "signal-check")

    for h, k in HYPOTHESES.items():
        y, w = S[k].to_numpy(), 1 / S[k + "_var"].to_numpy()
        ok = lambda m: one_test(y[m], d[m], seas[m], w[m])  # noqa: E731
        log(f"R1-{h}", h, "raw unadjusted spread", one_test(S[k + "_raw"], d, seas, w), "robustness")
        if h == "H1":
            log("R2-H1", h, "AVGO alone as custom silicon", one_test(S["AVGO_MEM"], d, seas, 1 / S["AVGO_MEM_var"].to_numpy()), "robustness")
        log(f"R3-{h}", h, "unweighted", one_test(y, d, seas), "robustness")
        X0 = year_dummies(yr)
        log(f"R4-{h}", h, "calendar-year fixed effects", one_test(y, d, seas, w, X0=X0), "robustness")
        log(f"R5-{h}", h, "RAISE permuted within calendar year", {"b": res[h]["b"], "p": permutation_p(y, d, w, yr) if enough(d) else np.nan, "n": len(y)}, "robustness")
        log(f"R6-{h}", h, "Type F events removed", ok(~S["has_F"].to_numpy(bool)), "robustness")
        log(f"R7-{h}", h, "all G5 clash dates removed", ok(~S[["clash_a", "clash_b", "clash_c"]].any(axis=1).to_numpy()), "robustness")
        b, se, nu, tw = student_t_fit(y, d, w)
        low = [str(S["event_date"].iloc[i].date()) for i in np.argsort(tw)[:5]]
        log(f"R8-{h}", h, f"Student-t refit (dof {nu:.1f}); normal-approximation interval; lowest-weight dates {', '.join(low)}",
            {"b": b, "p": np.nan, "n": len(y), "lo": b - 1.96 * se, "hi": b + 1.96 * se}, "robustness")
        Q = regression_sample(E, "signal_noQ")
        log(f"R9-{h}", h, "word-only (Type Q) codes set to 0", one_test(Q[k], Q["RAISE"], Q["season"], 1 / Q[k + "_var"].to_numpy()), "robustness")
    pd.DataFrame(led).to_csv(OUT / "tests_run.csv", index=False)

    path = []
    for _, e in S.iterrows():
        f = fit_window(store, e["event_date"], OUTCOMES["CUS_MEM"])
        for k in range(1, 6):
            try:
                path.append({"event_date": e["event_date"].date(), "RAISE": e["RAISE"], "k": k,
                             "abnormal": abnormal(store, e["event_date"], k, OUTCOMES["CUS_MEM"], f)})
            except IndexError:
                path.append({"event_date": e["event_date"].date(), "RAISE": e["RAISE"], "k": k, "abnormal": np.nan})
    pd.DataFrame(path).to_csv(OUT / "path.csv", index=False)
    split = S["event_date"] >= "2025-01-01"
    res["split_2025"] = {n: {h: float(np.average(S[k][m & (d == 1)], weights=1 / S[k + "_var"][m & (d == 1)]) -
                                      np.average(S[k][m & (d == 0)], weights=1 / S[k + "_var"][m & (d == 0)]))
                             if (m & (d == 1)).any() and (m & (d == 0)).any() else None for h, k in HYPOTHESES.items()}
                         for n, m in (("before_2025", ~split), ("from_2025", split))}
    (OUT / "results.json").write_text(json.dumps(res, indent=2, default=str) + "\n")
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
