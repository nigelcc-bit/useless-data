"""What could the death-cross test have seen? Post-result check, added 25 Dec 2026 (see REVISIONS.md).

Descriptive. It does not re-run or change any pre-registered test. It answers three questions
about the primary P2 test (NDX-21, horizons 63, 126 and 252 sessions):

  1. False alarms: how often the locked rule says CONTRADICTED when crosses carry no information.
  2. Detection: how often it says CONTRADICTED when a gap is planted in the 252-session return.
  3. Range: which gaps the real data do not reject at the 10% level, per horizon.

Method
- No-information price paths: stationary block bootstrap of NDX daily log returns, same length as the
  real series. Mean block 20 sessions, the primary null of the bear-trap study's Study A; 252 sessions
  is a sensitivity. Whatever follows a cross on such a path is chance.
- Each path goes through run.py's own functions: crosses, drawdown buckets, pools, entry at t+1.
- The rule: BH at q = 0.10 over 20 tests; CONTRADICTED if any NDX-21 horizon is rejected. A path
  replaces the six NDX P2 p-values (NDX-21 and its exact duplicate NDX-0); the other 14 are held at
  their published values, because the paths carry no Composite or fed-funds series.
- Planted gap: a constant added to the 252-session return of every cross on the path.
- Range: gaps not rejected by the study's own two-sided placebo test at 10% (test inversion). A second
  range resamples crosses by calendar year, because the placebo treats crosses as independent.

Usage, from the repo root:  python3 quick-lookups/2026-12-18-nasdaq-death-cross/power_check.py
Reads data/ and outputs/tests.csv; writes outputs/power_*.csv and outputs/power_check.json. About 1 to 2 minutes.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import run as R  # noqa: E402  (this folder's run.py)
from src.inference import stationary_bootstrap_idx  # noqa: E402  (bear-trap study, path set by run.py)

N_PATHS = 400
BLOCKS = (20, 252)          # first is primary
GAPS = (0.05, 0.10, 0.15, 0.20, 0.25)
SEED = 7
Q = 0.10


def split(c: pd.Series):
    """Event and pool returns by bucket, per horizon, exactly as run.main() builds them for NDX-21."""
    fwd = R.fwd_table(c)
    pls = R.pools(c, fwd)
    dd = c / c.rolling(R.LB, min_periods=R.LB).max() - 1
    ev = R.counted(c, 21)
    ev = ev[ev != R.LIVE]
    bucket = pd.Series([R.bucket_of(dd[d]) if pd.notna(dd[d]) else None for d in ev], index=ev, dtype=object)
    out = {}
    for h in R.TEST_H:
        col = f"r{h}"
        r = fwd.loc[ev, col]
        keep = r.notna() & bucket.notna()
        r, b = r[keep], bucket[keep]
        by_ev = {k: r[b == k].to_numpy() for k in b.unique()}
        by_pool = {k: pls[k][col].dropna().to_numpy() for k in by_ev}
        out[h] = dict(r=r, b=b, by_ev=by_ev, by_pool=by_pool)
    return out


def gap(s) -> float:
    n = sum(len(v) for v in s["by_ev"].values())
    return float(s["r"].mean() - sum(len(v) * s["by_pool"][k].mean() for k, v in s["by_ev"].items()) / n)


def pval(s, add: float = 0.0) -> float:
    shifted = {k: v + add for k, v in s["by_ev"].items()}
    return R.two_sided(R.stratified_placebo_p(shifted, s["by_pool"], B=R.B, seed=R.SEED))


def published() -> pd.Series:
    return pd.read_csv(R.OUT / "tests.csv").set_index("id")["raw_p"]


def contradicted(p: dict, pub: pd.Series) -> bool:
    """The locked P2 rule with this path's NDX p-values in place of the published ones."""
    raw = pub.copy()
    for h, v in p.items():
        raw[f"P2-NDX-21-{h}"] = raw[f"P2-NDX-0-{h}"] = v
    rej = R.benjamini_hochberg(raw, q=Q)["reject_q"].fillna(False).astype(bool)
    return bool(rej[[f"P2-NDX-21-{h}" for h in p]].any())


def one_path(task):
    block, i = task
    ndx = R.load()[2]       # Yahoo ^NDX: the series the study used after its splice kill condition fired
    lr = np.diff(np.log(ndx.to_numpy()))
    rng = np.random.default_rng([SEED, block, i])
    c = pd.Series(100 * np.exp(np.r_[0.0, np.cumsum(lr[stationary_bootstrap_idx(len(lr), len(lr), block, rng)])]),
                  index=ndx.index)
    s, pub = split(c), published()
    p = {h: pval(s[h]) for h in R.TEST_H}
    row = {"mean_block": block, "path": i, "n_252": len(s[252]["r"]), "contradicted": contradicted(p, pub)}
    row.update({f"p_{h}": p[h] for h in p} | {f"gap_{h}": gap(s[h]) for h in p})
    for g in GAPS:
        for sign, name in ((1, "plus"), (-1, "minus")):
            row[f"contradicted_{name}_{round(g * 100)}"] = contradicted({**p, 252: pval(s[252], sign * g)}, pub)
    return row


def real_ranges() -> pd.DataFrame:
    s, pub, rows = split(R.load()[2]), published(), []
    for h in R.TEST_H:
        x, obs, p = s[h], gap(s[h]), pval(s[h])
        assert abs(p - pub[f"P2-NDX-21-{h}"]) < 1e-9, "published p-value not reproduced"
        rng = np.random.default_rng(R.SEED)
        n = len(x["r"])
        draws = sum(rng.choice(x["by_pool"][k], size=(R.B, len(v)), replace=True).sum(axis=1)
                    for k, v in x["by_ev"].items()) / n
        null = draws - (x["r"].mean() - obs)      # placebo gap, centred on the bucket-weighted pool mean
        # second range: resample calendar years of crosses; each cross minus its own bucket's pool mean
        exc = x["r"] - x["b"].map({k: v.mean() for k, v in x["by_pool"].items()}).astype(float)
        yrs = [g.to_numpy() for _, g in exc.groupby(exc.index.year)]
        rng = np.random.default_rng(R.SEED)
        boot = [np.concatenate([yrs[j] for j in rng.integers(0, len(yrs), len(yrs))]).mean() for _ in range(R.B)]
        rows.append(dict(horizon=h, n=n, gap_pts=100 * obs, p=p,
                         lo90_pts=100 * (obs - np.quantile(null, 0.95)), hi90_pts=100 * (obs - np.quantile(null, 0.05)),
                         year_boot_lo90_pts=100 * np.quantile(boot, 0.05), year_boot_hi90_pts=100 * np.quantile(boot, 0.95)))
    return pd.DataFrame(rows)


def main():
    ranges = real_ranges()
    with ProcessPoolExecutor() as ex:
        sims = pd.DataFrame(ex.map(one_path, [(b, i) for b in BLOCKS for i in range(N_PATHS)], chunksize=10))
    rows = []
    for b, g in sims.groupby("mean_block"):
        rows.append(dict(mean_block=b, planted_gap_pts=0, runs=len(g), rate_plus=g.contradicted.mean(),
                         rate_minus=g.contradicted.mean()))
        for x in GAPS:
            k = round(x * 100)
            rows.append(dict(mean_block=b, planted_gap_pts=k, runs=len(g), rate_plus=g[f"contradicted_plus_{k}"].mean(),
                             rate_minus=g[f"contradicted_minus_{k}"].mean()))
    det = pd.DataFrame(rows)
    det["rate_both"] = (det.rate_plus + det.rate_minus) / 2
    ranges.to_csv(R.OUT / "power_range90.csv", index=False, float_format="%.4f")
    det.to_csv(R.OUT / "power_detection.csv", index=False, float_format="%.4f")
    sims.to_csv(R.OUT / "power_paths.csv", index=False, float_format="%.6f")
    (R.OUT / "power_check.json").write_text(json.dumps({
        "paths_per_block": N_PATHS, "seed": SEED, "primary_mean_block": BLOCKS[0],
        "false_alarm_rate": {str(b): float(g.contradicted.mean()) for b, g in sims.groupby("mean_block")},
        "single_horizon_p_below_0.10": {str(b): {str(h): float((g[f"p_{h}"] < 0.10).mean()) for h in R.TEST_H}
                                        for b, g in sims.groupby("mean_block")},
        "sd_of_252_gap_pts_across_paths": {str(b): float(100 * g.gap_252.std()) for b, g in sims.groupby("mean_block")},
    }, indent=2) + "\n")
    print(ranges.round(2).to_string(index=False), det.round(4).to_string(index=False),
          (R.OUT / "power_check.json").read_text(), sep="\n\n")


if __name__ == "__main__":
    main()
