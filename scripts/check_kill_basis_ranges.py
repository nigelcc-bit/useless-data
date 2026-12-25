"""Post-hoc, 25 Dec 2026: the two 90% ranges quoted in 'Kill basis' lines that had no script. Reads committed files only.

    python scripts/check_kill_basis_ranges.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

STUDIES = Path(__file__).resolve().parent.parent / "studies"

# 1. Fed path vs term premium, H3: range of the 2026 R2 of daily 10y on 2y changes, 10-day block bootstrap
f = pd.read_csv(STUDIES / "11-2026-fed-path-vs-term-premium/data/raw/fred_daily.csv", index_col=0, parse_dates=True)
d = f[["DGS10", "DGS2"]].dropna().diff().dropna()["2026-01-01":"2026-11-13"].to_numpy()
rng, block, sims = np.random.default_rng(7), 10, []
for _ in range(20000):
    starts = rng.integers(0, len(d) - block + 1, len(d) // block + 1)
    i = (starts[:, None] + np.arange(block)).ravel()[: len(d)]
    sims.append(np.corrcoef(d[i].T)[0, 1] ** 2)
lo, hi = np.quantile(sims, [0.05, 0.95])
print(f"H3 2026 R2 {np.corrcoef(d.T)[0, 1] ** 2:.3f}, 90% range {lo:.2f} to {hi:.2f}, bar 0.43")

# 2. Bandwidth H2: highest upper end of the 90% range for net return a year, across the 28 cells
b = pd.read_csv(STUDIES / "11-2026-bandwidth-false-discovery/out/wf_results.csv")
upper = b.ann_mean_net + 1.645 * (b.ann_mean_net / b.t_nw_net).abs()
print(f"Bandwidth cells {len(b)}, highest upper end {upper.max() * 100:+.1f}% a year")
