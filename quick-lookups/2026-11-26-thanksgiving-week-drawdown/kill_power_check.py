"""C2 fade: 90% range of the drop, and the chance of seeing the whole edge disappear. (v2, 25 Dec 2026)

Descriptive, written after the result was known. Re-runs no pre-registered test. Exact, no simulation.

    python kill_power_check.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).parent
ev = pd.read_csv(HERE / "data" / "gspc_thanksgiving_events.csv").set_index("year").loc[1950:2025]
tr = pd.read_csv(HERE / "outputs" / "trials.csv").set_index("id")
up = ev.week_ret > 0
a, b = up.loc[:1987], up.loc[1988:]
n1, n2, k1, k2 = len(a), len(b), int(a.sum()), int(b.sum())
assert abs(stats.fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])[1] - tr.loc["C2-hit", "raw_p"]) < 1e-9

p1, p2 = k1 / n1, k2 / n2
base = float(tr.loc["C1-week-hit", "null_median"])      # ordinary four-day weeks
se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
z = stats.norm.ppf(0.95)
whole_edge = p1 - base                                  # smallest effect that matters, chosen after the result

# exact chance that the study's Fisher test reaches 5% if the later half ran at the ordinary rate
P1, P2 = stats.binom.pmf(np.arange(n1 + 1), n1, p1), stats.binom.pmf(np.arange(n2 + 1), n2, base)
chance = sum(P1[i] * P2[j] for i in range(n1 + 1) for j in range(n2 + 1)
             if stats.fisher_exact([[i, n1 - i], [j, n2 - j]])[1] < 0.05)
out = dict(early=[k1, n1], late=[k2, n2], drop=p1 - p2, lo=p1 - p2 - z * se, hi=p1 - p2 + z * se,
           ordinary_rate=base, whole_edge=whole_edge, chance=float(chance))
(HERE / "outputs" / "kill_power_check.json").write_text(json.dumps(out, indent=2) + "\n")
print(json.dumps(out, indent=2))
