"""G6 power calculation and verdict reachability. Uses non-event days only.

    python -m src.power            # docs/capex_power.json
    python -m src.power --reach    # docs/capex_verdict_reachability.md, uses the draws saved by the first

Both use all CPU cores. Detectable effect = full rule: H1 comes out SUPPORTED (PREREG Revision 1).
"""
from __future__ import annotations

import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from .config import (B, DATA, DOCS, GUARD_AFTER, HYPOTHESES, MDE_LIMIT, N_SIM, OUTCOMES, P_MAX, POWER, RW_MAX,
                     SAMPLE_END, SAMPLE_START, SEED)
from .events import load_events, regression_sample
from .inference import WCR, romano_wolf
from .prices import PriceStore, design, fit_window, spread
from .stability import stability
from .verdict import verdict


def oos_residuals(store: PriceStore, start, end, legs_map, exclude, days=None) -> pd.DataFrame:
    """Out-of-sample abnormal spreads on single days d, each from the model a T = d-1 event would use."""
    ds = store.days[(store.days >= start) & (store.days <= end)] if days is None else pd.DatetimeIndex(days)
    rows = {}
    for d in ds:
        i = store._pos[d]
        if days is None and exclude[i]:
            continue
        t = store.days[i - 1]
        r = store.returns([d])
        rows[d] = {}
        for k, legs in legs_map.items():
            f = fit_window(store, t, legs, exclude)
            if f["coef"] is not None:
                rows[d][k] = float(spread(r, legs)[0] - (design(r) @ f["coef"])[0])
                rows[d][k + "_sd"] = np.sqrt(f["var"])
    return pd.DataFrame(rows).T


def early_mask(store, dates) -> np.ndarray:
    m = np.zeros(len(store.days), bool)
    for d in pd.to_datetime(dates):
        i = store._pos[d]
        m[i:i + GUARD_AFTER + 1] = True
    return m


def noise_ratio(store, early_dates) -> dict:
    """SD of abnormal spreads the day after 2016-2022 reports / SD on non-event days, 2016-2022."""
    ex = early_mask(store, early_dates) | store.guarded
    non = oos_residuals(store, "2016-01-01", "2022-12-31", OUTCOMES, ex)
    evd = oos_residuals(store, None, None, OUTCOMES, ex, days=[store.shift(d, 1) for d in early_dates])
    return {k: {"sd_event": float(evd[k].std(ddof=1)), "sd_non_event": float(non[k].std(ddof=1)),
                "ratio": float(evd[k].std(ddof=1) / non[k].std(ddof=1)), "n_event": int(evd[k].notna().sum()),
                "n_non_event": int(non[k].notna().sum())} for k in OUTCOMES}


def season_block_sampler(res: pd.DataFrame, ev: pd.DataFrame, store, rng):
    """For each season, take one random contiguous run of non-event days and assign the season's
    events to it at their real spacing, so dependence within a season is kept."""
    z = np.column_stack([res[k] / res[k + "_sd"] for k in OUTCOMES])
    pos = np.array([store._pos[d] for d in ev["event_date"]])
    groups = [np.flatnonzero((ev["season"] == s).to_numpy()) for s in ev["season"].unique()]

    def draw():
        out = np.empty((len(ev), len(OUTCOMES)))
        for g in groups:
            off = np.arange(len(g)) if len(g) == 1 else np.minimum(pos[g] - pos[g].min(), len(z) - 1)
            st = rng.integers(0, len(z) - off.max())
            out[g] = z[st + off]
        return out
    return draw


def raw_p(ts: dict) -> dict:
    return {k: float((1 + np.sum(d >= t - 1e-12)) / (len(d) + 1)) for k, (t, d) in ts.items()}


def eighty_point(pw: dict) -> float:
    """Smallest effect with 80% power, linear between whole points."""
    for e in range(1, 9):
        if pw[e] >= POWER:
            return e - 1 + (POWER - pw[e - 1]) / (pw[e] - pw[e - 1])
    return float("inf")


def setup():
    ev_all = load_events()
    rel = pd.read_csv(DATA / "releases.csv")
    store = PriceStore(pd.to_datetime(rel["report_date"]).unique())
    ev = regression_sample(ev_all)
    var = {k: np.array([fit_window(store, d, legs)["var"] for d in ev["event_date"]]) for k, legs in OUTCOMES.items()}
    return store, ev, var


def main():
    store, ev, var = setup()
    early = pd.read_csv(DATA / "early_report_dates.csv")["report_date"].unique()
    nr = noise_ratio(store, early)
    scale = {k: max(1.0, nr[k]["ratio"]) for k in OUTCOMES}
    res = oos_residuals(store, SAMPLE_START, SAMPLE_END, OUTCOMES, store.guarded).dropna()
    d, seas = ev["RAISE"].to_numpy(), ev["season"].to_numpy()
    keys = list(OUTCOMES)
    rng = np.random.default_rng(SEED)
    draw = season_block_sampler(res, ev, store, rng)
    noise = np.stack([draw() * np.column_stack([np.sqrt(var[k]) * scale[k] for k in keys]) for _ in range(N_SIM)])
    np.save(DATA / "raw" / "noise.npy", noise)
    # The effect is placed in custom silicon: it enters CUS_MEM and CUS_GPU, not GPU_MEM.
    R = {e: simulate(e * d) for e in range(9)}
    power = {k: {e: float(np.mean(R[e]["p"][:, j] <= P_MAX)) for e in R} for j, k in enumerate(keys[:2])}
    both = {e: float(R[e]["sig"].mean()) for e in R}
    three = {e: float(np.mean(verdicts(R[e], 3) == "SUPPORTED")) for e in R}
    full = {e: float(np.mean(verdicts(R[e], 4) == "SUPPORTED")) for e in R}
    fe = {e: float(R[e]["check4"].mean()) for e in R}
    size_fe = float(np.mean(R[0]["p_fe"] <= P_MAX))
    mde_p, mde_full = eighty_point(power["CUS_MEM"]), eighty_point(full)
    out = {"noise_ratio": nr, "scale_used": scale, "n_events": len(ev), "n_raise": int(d.sum()),
           "seasons": int(len(np.unique(seas))), "n_sim": N_SIM, "bootstrap_draws": B,
           "median_event_sd_after_scaling": {k: float(np.median(np.sqrt(var[k])) * scale[k]) for k in keys},
           "size_at_zero_p05": {k: float(np.mean(R[0]["p"][:, j] <= P_MAX)) for j, k in enumerate(keys)},
           "size_at_zero_p05_H1_year_fixed_effects": size_fe,
           "familywise_error_at_zero_rw10": float(np.mean(R[0]["rw_min"] <= RW_MAX)),
           "note": "The simulated effect sits in custom silicon, so GPU_MEM (H3) always has a true effect of zero. H3 power is not estimated.",
           "power_p05_only": power, "H1_p05_and_romano_wolf": both, "H1_supported_three_checks": three,
           "H1_supported_full_rule": full, "H1_passes_check_4": fe,
           "detectable_effect_H1_full_rule": finite(mde_full), "detectable_effect_H1_p_only": finite(mde_p),
           "detectable_effect_H1_p_and_romano_wolf": finite(eighty_point(both)),
           "detectable_effect_H1_three_checks": finite(eighty_point(three)),
           "limit": MDE_LIMIT, "within_limit": bool(mde_full <= MDE_LIMIT)}
    (DOCS / "capex_power.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=1))


NAMES = ["DESCRIPTIVE ONLY", "FRAGILE", "SUPPORTED", "OPPOSITE SIGN", "NOT RESOLVED"]


def finite(x):
    """JSON has no infinity: None means 80% is not reached at any effect up to 8 points."""
    return float(x) if np.isfinite(x) else None


def _chunk(args):
    """One block of simulations: H1's p, Romano-Wolf p and four checks through the locked code."""
    shift, lo, hi = args
    _, ev, var = setup()
    noise = np.load(DATA / "raw" / "noise.npy", mmap_mode="r")
    keys, d, seas = list(OUTCOMES), ev["RAISE"].to_numpy(), ev["season"].to_numpy()
    cl, yr, k = ev["clash_a"].to_numpy(bool), ev["event_date"].dt.year.to_numpy(), HYPOTHESES["H1"]
    eng = {q: WCR(d, seas, 1 / var[q]) for q in keys}
    out = []
    for s in range(lo, hi):
        ys = {q: noise[s, :, j] + (shift if q != "GPU_MEM" else 0) for j, q in enumerate(keys)}
        ts = {q: eng[q].tstats(ys[q]) for q in keys}
        p, rw = raw_p(ts), romano_wolf(ts)
        c, det = stability(ys[k], d, seas, 1 / var[k], cl, yr, detail=True)
        out.append([*(p[q] for q in keys), rw[k], min(rw.values()), eng[k].estimate(ys[k])[0], *c, det["p_year_fe"]])
    return out


def simulate(shift, n=N_SIM) -> dict:
    """`shift` (one number per date) is added to CUS_MEM and CUS_GPU in every simulation."""
    w = os.cpu_count() or 1
    cut = np.linspace(0, n, 4 * w + 1).astype(int)
    with ProcessPoolExecutor(w) as ex:
        a = np.array([r for ch in ex.map(_chunk, [(np.asarray(shift, float), i, j) for i, j in zip(cut, cut[1:])]) for r in ch])
    return {"p": a[:, :3], "rw": a[:, 3], "rw_min": a[:, 4], "b": a[:, 5], "checks": a[:, 6:10].astype(bool),
            "check4": a[:, 9].astype(bool), "p_fe": a[:, 10], "sig": (a[:, 0] <= P_MAX) & (a[:, 3] <= RW_MAX)}


def verdicts(r: dict, n_checks: int, mode="CONFIRMATORY") -> np.ndarray:
    return np.array([verdict(mode, b, p[0], rw, bool(c[:n_checks].all())) for b, p, rw, c in zip(r["b"], r["p"], r["rw"], r["checks"])])


def year_gap(ev, w, target: float) -> tuple[np.ndarray, float]:
    """A level shift for every 2024-2026 date against 2023, the same for raise and no-change dates,
    sized so that the pooled b is `target` while every within-year effect is zero."""
    late = (ev["event_date"].dt.year >= 2024).to_numpy(float)
    d = ev["RAISE"].to_numpy()
    step = target / WCR(d, ev["season"].to_numpy(), w, b=1).estimate(late)[0]
    return step * late, float(step)


def reach_main(n=N_SIM):
    _, ev, var = setup()
    d, cl = ev["RAISE"].to_numpy(), ev["clash_a"].to_numpy(bool)
    clash_only = d * cl * d.sum() / (d * cl).sum()                     # same average effect, clash dates only
    cases = [("CONFIRMATORY", "-8, even", -8 * d), ("CONFIRMATORY", "0", 0 * d), ("CONFIRMATORY", "+8, even", 8 * d),
             ("DESCRIPTIVE", "+8, even", 8 * d), ("CONFIRMATORY", "+3, even", 3 * d),
             ("CONFIRMATORY", "+3, all on memory-clash dates", 3 * clash_only)]
    head = " | ".join(NAMES) + " |"
    L = ["# Verdict reachability (H1, simulated data)", "",
         f"Real event dates, `RAISE` vector, seasons and weights; season-blocked non-event residuals; {n} simulations per row, through the "
         "real verdict function with all four stability checks. Written by `src/power.py`; no event-window return is used. "
         "H1 and H2 carry the effect and H3 is zero.", "",
         "| Mode | True average effect (pts) and spread over raise dates | " + head, "|---|---|" + "---|" * 5]
    seen = set()
    row = lambda v: " | ".join(f"{np.mean(v == x):.1%}" for x in NAMES) + " |"  # noqa: E731
    for mode, label, shift in cases:
        v = verdicts(simulate(shift, n), 4, mode)
        seen |= set(v)
        L.append(f"| {mode} | {label} | {row(v)}")
    L += ["", f"Every verdict row reached at least once: **{'yes' if seen == set(NAMES) else 'NO'}**.", "",
          "## Pure year gap", "",
          "Zero effect inside every calendar year. All 2024 to 2026 dates, raise and no-change alike, are shifted against 2023 by a constant "
          "sized so that the pooled `b` is +3 or -3. Any SUPPORTED or OPPOSITE SIGN here is a false positive. `CONFIRMATORY` rule.", "",
          "| Pooled b (pts) | Year shift (pts) | Checks used | " + head + " Wrong confirmatory verdicts |", "|---|---|---|" + "---|" * 6]
    worst = 0.0
    for target in (3, -3):
        shift, step = year_gap(ev, 1 / var["CUS_MEM"], target)
        r = simulate(shift, n)
        for c in (3, 4):
            v = verdicts(r, c)
            bad = float(np.isin(v, ["SUPPORTED", "OPPOSITE SIGN"]).mean())
            worst = max(worst, bad) if c == 4 else worst
            L.append(f"| {target:+d} | {step:+.2f} | {'three' if c == 3 else 'four'} | {row(v)} {bad:.1%} |")
    L += ["", f"Stop rule: with four checks, at most 10% of runs may be SUPPORTED or OPPOSITE SIGN. Largest share: **{worst:.1%}**, "
          f"**{'within the rule' if worst <= 0.10 else 'STOP'}**."]
    (DOCS / "capex_verdict_reachability.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    import sys
    reach_main() if "--reach" in sys.argv else main()
