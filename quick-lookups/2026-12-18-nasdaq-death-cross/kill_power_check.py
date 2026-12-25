"""P3, rising against falling 200-day average: 90% range and chance of finding a 5-point gap. (v3, 25 Dec 2026)

Descriptive, written after the result was known. Re-runs no pre-registered test. Input: outputs/events.csv.

    python kill_power_check.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).parent
SEM, DRAWS, SEED = 0.05, 40_000, 7      # five points over 126 sessions, chosen after the result was known

e = pd.read_csv(HERE / "outputs" / "events.csv")
e = e[e["set"] == "NDX-21"].dropna(subset=["r126"])
up, dn = e[e.slope200_20 > 0].r126.to_numpy(), e[e.slope200_20 <= 0].r126.to_numpy()
ci = stats.ttest_ind(up, dn, equal_var=False).confidence_interval(0.90)

# noise = both groups' returns around their own means, pooled; the bar is set so chance alone passes 5% of the time
noise = np.r_[up - up.mean(), dn - dn.mean()]
rng = np.random.default_rng(SEED)
g, h = rng.choice(noise, (DRAWS, len(up))), rng.choice(noise, (DRAWS, len(dn)))
t = lambda a, b: (a.mean(1) - b.mean(1)) / np.sqrt(a.var(1, ddof=1) / a.shape[1] + b.var(1, ddof=1) / b.shape[1])
bar = np.quantile(t(g, h), 0.95)
g, h = rng.choice(noise, (DRAWS, len(up))), rng.choice(noise, (DRAWS, len(dn)))
chance = {s: float((t(g + s / 100, h) > bar).mean()) for s in (0, 5, 10, 15, 20, 25)}
out = dict(n_rising=len(up), n_falling=len(dn), mean_rising=up.mean(), mean_falling=dn.mean(), gap=up.mean() - dn.mean(),
           lo=ci.low, hi=ci.high, smallest_effect=SEM, chance=chance[5], chance_by_gap_points=chance)
(HERE / "outputs" / "kill_power_check.json").write_text(json.dumps(out, indent=2, default=float) + "\n")
print(json.dumps(out, indent=2, default=float))
