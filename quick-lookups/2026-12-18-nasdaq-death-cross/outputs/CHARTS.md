# Charts

Each chart has a PNG, an SVG and the CSV behind it. All figures are computed by `run.py` from the committed data; nothing is approximate.

| # | Chart | Method | Files |
|---|---|---|---|
| 1 | NDX death crosses since 1986: 25 counted events plus the live 15 Dec 2026 cross | Event study (event markers) | `chart1_ndx_crosses.png` / `.svg` / `.csv` |
| 2 | NDX after death crosses vs drawdown-matched days: no gap beyond noise at any horizon | Event study vs matched base rate | `chart2_forward_vs_pool.png` / `.svg` / `.csv` |
| 3 | Rising vs falling 200-day, hiking vs not: wide intervals, small groups | Conditional frequency with Beta(1,1) 90% intervals | `chart3_p3_p4_splits.png` / `.svg` / `.csv` |
| 4 | Live cross vs its three nearest past crosses (n = 3, anecdote) | Analogue overlay | `chart4_live_vs_analogues.png` / `.svg` / `.csv` |

![chart 1](chart1_ndx_crosses.png)
![chart 2](chart2_forward_vs_pool.png)
![chart 3](chart3_p3_p4_splits.png)
![chart 4](chart4_live_vs_analogues.png)

Source: Yahoo `^NDX` (all dates, after the splice kill condition fired), FRED `NASDAQCOM` and `FEDFUNDS`; data to 2026-12-16.
