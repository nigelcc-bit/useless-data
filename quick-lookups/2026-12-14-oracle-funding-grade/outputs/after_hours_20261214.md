# ORCL after-hours move, 14 Dec 2026 (DESCRIPTIVE, NOT SCORED)

Source: Interactive Brokers, `get_price_history`, ORCL conid 272800 (NYSE), 5-minute bars, `outside_rth = true`, pulled 00:01 UTC 15 Dec 2026. Bars in `data/ibkr_orcl_5min_20261214_post.csv`. Regular-session close from the IBKR daily bar.

| Item | Price | vs 14 Dec close |
|---|---|---|
| 14 Dec regular-session close (IBKR daily bar) | 98.60 | |
| After-hours high (16:05-16:10 ET bar, right after the release) | 105.60 | +7.10% |
| After-hours low after the release (from 16:05 ET) | 98.49 | -0.11% |
| Last trade at pull time (18:58:52 ET; IBKR snapshot, REALTIME) | 100.01 | **+1.43%** |

- The post-market session runs to 20:00 ET, so this is a snapshot about one hour before it ended, not the final after-hours print.
- The move faded from +7.1% to about +1.4% during the call, which began at 17:00 ET.
- IBKR's snapshot `change` field (+2.91%) is measured against the 11 Dec close of 97.18, not 14 Dec, so it is not used.
- Not scored. The scored window is the 14 Dec close to the 15 Dec close (run 2).
