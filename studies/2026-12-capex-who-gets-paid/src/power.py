"""G6 power calculation and verdict reachability. Uses non-event days only.

    python -m src.power            # docs/capex_power.json (about 70 s)
    python -m src.power --reach    # docs/capex_verdict_reachability.md, uses the draws saved by the first
"""
from __future__ import annotations

import json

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
    eng = {k: WCR(d, seas, 1 / var[k]) for k in keys}
    rng = np.random.default_rng(SEED)
    draw = season_block_sampler(res, ev, store, rng)
    noise = np.stack([draw() * np.column_stack([np.sqrt(var[k]) * scale[k] for k in keys]) for _ in range(N_SIM)])
    # The effect is placed in custom silicon: it enters CUS_MEM and CUS_GPU, not GPU_MEM.
    power = {k: {} for k in keys}
    both, fwer = {}, None
    for eff in range(0, 9):
        hit, sig, anyrej = {k: 0 for k in keys}, 0, 0
        for s in range(N_SIM):
            ts = {k: eng[k].tstats(noise[s, :, j] + (eff if k != "GPU_MEM" else 0) * d) for j, k in enumerate(keys)}
            p, rw = raw_p(ts), romano_wolf(ts)
            for k in keys:
                hit[k] += p[k] <= P_MAX
            sig += p["CUS_MEM"] <= P_MAX and rw["CUS_MEM"] <= RW_MAX
            anyrej += min(rw.values()) <= RW_MAX
        for k in keys:
            power[k][eff] = hit[k] / N_SIM
        both[eff] = sig / N_SIM
        if eff == 0:
            fwer = anyrej / N_SIM
    mde, mde_both = eighty_point(power["CUS_MEM"]), eighty_point(both)
    out = {"noise_ratio": nr, "scale_used": scale, "n_events": len(ev), "n_raise": int(d.sum()),
           "seasons": int(len(np.unique(seas))), "n_sim": N_SIM, "bootstrap_draws": B, "power_at_p05": power,
           "median_event_sd_after_scaling": {k: float(np.median(np.sqrt(var[k])) * scale[k]) for k in keys},
           "size_at_zero": {k: power[k][0] for k in keys}, "H1_power_with_romano_wolf": both, "familywise_error_at_zero_rw10": fwer,
           "detectable_effect_H1": float(mde), "detectable_effect_H1_with_romano_wolf": float(mde_both),
           "within_limit": bool(mde <= MDE_LIMIT)}
    (DOCS / "capex_power.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=1))
    np.save(DATA / "raw" / "noise.npy", noise)


def reach_main():
    _, ev, var = setup()
    reach(ev, var, np.load(DATA / "raw" / "noise.npy"), list(OUTCOMES), ev["RAISE"].to_numpy(), ev["season"].to_numpy())


def reach(ev, var, noise, keys, d, seas, n=400):
    """Real event structure through the real verdict function. H1 and H2 effects are set to the
    stated value; H3 = H1 - H2 follows the identity with noise, i.e. a true effect of 0."""
    rows, cl = [], ev["clash_a"].to_numpy(bool)
    raises = np.flatnonzero(d == 1)
    eng = {k: WCR(d, seas, 1 / var[k]) for k in keys}
    names = ["DESCRIPTIVE ONLY", "FRAGILE", "SUPPORTED", "OPPOSITE SIGN", "NOT RESOLVED"]
    even = d.astype(float)
    clash_only = d * cl * len(raises) / max(1, int((d * cl).sum()))     # same average effect, clash dates only
    for mode, eff, shape, label in [("CONFIRMATORY", -8, even, "even"), ("CONFIRMATORY", 0, even, "even"), ("CONFIRMATORY", 8, even, "even"),
                                    ("DESCRIPTIVE", 8, even, "even"), ("CONFIRMATORY", 3, even, "even"),
                                    ("CONFIRMATORY", 3, clash_only, "all on memory-clash dates")]:
        cnt = dict.fromkeys(names, 0)
        for s in range(n):
            ys = {k: noise[s, :, j] + (eff if k != "GPU_MEM" else 0) * shape for j, k in enumerate(keys)}
            ts = {k: eng[k].tstats(ys[k]) for k in keys}
            p, rw = raw_p(ts), romano_wolf(ts)
            k = HYPOTHESES["H1"]
            b = eng[k].estimate(ys[k])[0]
            sig = p[k] <= P_MAX and rw[k] <= RW_MAX
            st = all(stability(ys[k], d, seas, 1 / var[k], cl)) if sig else False
            cnt[verdict(mode, b, p[k], rw[k], st)] += 1
        rows.append((mode, eff, label, cnt))
    L = ["# Verdict reachability (H1, simulated data)", "",
         f"Real event dates, `RAISE` vector, seasons and weights; season-blocked non-event residuals; {n} simulations per row. "
         "Written by `src/power.py`; no event-window return is used. In the +8 and -8 rows H1 and H2 carry the effect and H3 is zero.", "",
         "| Mode | True average effect (pts) | How it is spread over raise dates | " + " | ".join(names) + " |", "|---|---|---|" + "---|" * 5]
    for mode, eff, label, c in rows:
        L.append(f"| {mode} | {eff:+d} | {label} | " + " | ".join(f"{c[x] / n:.1%}" for x in names) + " |")
    ok = all(any(c[x] for *_, c in rows) for x in names)
    L += ["", f"Every verdict row reached at least once: **{'yes' if ok else 'NO'}**."]
    (DOCS / "capex_verdict_reachability.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    import sys
    reach_main() if "--reach" in sys.argv else main()
