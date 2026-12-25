"""What do the reclaim-return tests rule out, by index? (v3, 25 Dec 2026)

Descriptive, written after the results were known. Re-runs no pre-registered test. Uses the Study 1 event lists
and the study's own exact power function (src/power.py, N01). The benchmark is the drawdown-matched mean.

    python -m src.kill_power_check
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from src.power import BENCHMARK_MEANS, HORIZONS, ROOT, load_study1_events, mde_analytic, power_analytic, sample_stats, tost

SEM = {20: 0.02, 60: 0.03, 120: 0.05}   # smallest edge that matters, chosen after the results were known


def year_block_range(x: np.ndarray, years: np.ndarray, mu0: float, B: int = 10_000, seed: int = 7) -> tuple[float, float]:
    """90% range when whole calendar years are resampled, because cases close together share returns."""
    g = pd.DataFrame({"x": x, "y": years}).groupby("y").x.agg(["sum", "size"]).to_numpy()
    pick = np.random.default_rng(seed).integers(0, len(g), (B, len(g)))
    s = g[pick].sum(1)
    lo, hi = np.quantile(s[:, 0] / s[:, 1] - mu0, [0.05, 0.95])
    return float(lo), float(hi)


def main() -> list[dict]:
    rows = []
    for ix in ("SPX", "NDX"):
        ev = load_study1_events(ix)
        for h in HORIZONS:
            d = ev[ev["reclaimed"]].dropna(subset=[f"r{h}"])
            x, s, mu0 = d[f"r{h}"].to_numpy(float), sample_stats(d[f"r{h}"]), BENCHMARK_MEANS[ix][h]
            t = tost(x, mu0, SEM[h])
            lo, hi = year_block_range(x, d["entry_date"].dt.year.to_numpy(), mu0)
            rows.append(dict(index=ix, days=h, n=s["n"], gap=t["diff"], lo=t["ci90_lo"], hi=t["ci90_hi"], smallest_effect=SEM[h],
                             chance=power_analytic(SEM[h], s["n"], s["sd"]), edge_found_80pct=mde_analytic(s["n"], s["sd"]),
                             ruled_out=t["ci90_hi"] < SEM[h], year_block_lo=lo, year_block_hi=hi))
    return rows


if __name__ == "__main__":
    out = pd.DataFrame(main())
    out.to_csv(ROOT / "results" / "N01_power" / "kill_power_check.csv", index=False, float_format="%.6f")
    print((out.set_index(["index", "days"]) .round(4)).to_string())
