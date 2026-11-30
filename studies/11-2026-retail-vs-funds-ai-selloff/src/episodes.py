"""Episode definition (PREREG section "Episodes"). Uses NDX closes only; no flow data.

1. dd(t) = close(t) / max(close over the 120 sessions ending t) - 1.
2. A run = maximal block of consecutive sessions with dd <= -10%, whose first day is in
   [2018-01-01, 2026-09-30].
3. Run high date = date of the 120-session max close as of the run's first day.
   Run trough date = date of the minimum close from the high date to the run's last day,
   capped at 2026-09-30.
4. Merge: if the next run starts fewer than 40 sessions after the previous run's last day, the two
   are one episode: high = the earlier high, trough = minimum close over the merged span.
5. Window = high date to trough date (inclusive).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
START, END = pd.Timestamp("2018-01-01"), pd.Timestamp("2026-09-30")
LOOKBACK, DD, MERGE_GAP = 120, -0.10, 40


def load_ndx() -> pd.Series:
    d = pd.read_csv(ROOT / "data" / "raw" / "yahoo_ndx_daily.csv", parse_dates=["date"])
    return d.set_index("date")["close"].astype(float)


def episodes(close: pd.Series) -> pd.DataFrame:
    c = close.loc[:END]
    roll = c.rolling(LOOKBACK, min_periods=LOOKBACK)
    hi = roll.max()
    hi_pos = roll.apply(lambda w: np.argmax(w), raw=True)  # position of max inside window
    dd = c / hi - 1
    below = (dd <= DD).to_numpy()
    idx = c.index
    runs, i = [], 0
    while i < len(c):
        if below[i]:
            j = i
            while j + 1 < len(c) and below[j + 1]:
                j += 1
            if START <= idx[i] <= END:
                hpos = i - (LOOKBACK - 1) + int(hi_pos.iloc[i])
                runs.append([hpos, i, j])
            i = j + 1
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and r[1] - merged[-1][2] < MERGE_GAP:
            merged[-1][2] = r[2]
            merged[-1].append("merged")
        else:
            merged.append(r)
    rows = []
    for m in merged:
        hpos, first, last = m[0], m[1], m[2]
        seg = c.iloc[hpos:last + 1]
        tdate = seg.idxmin()
        rows.append(dict(episode=len(rows) + 1, high_date=idx[hpos].date(), high_close=round(c.iloc[hpos], 2),
                         cross_date=idx[first].date(), trough_date=tdate.date(), trough_close=round(seg.min(), 2),
                         depth_pct=round((seg.min() / c.iloc[hpos] - 1) * 100, 1),
                         sessions_high_to_trough=int(c.index.get_loc(tdate) - hpos),
                         merged_runs=1 + m.count("merged") if len(m) > 3 else 1,
                         open_at_end=bool(last == len(c) - 1)))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    E = episodes(load_ndx())
    E.to_csv(ROOT / "outputs" / "episodes.csv", index=False)
    print(E.to_markdown(index=False))
