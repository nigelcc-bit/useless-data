# IBKR daily bars used for run 2 scoring

Pulled about 22:31 UTC on 15 Dec 2026 (17:31 ET, after the US close) through the Interactive Brokers connector, `get_price_history`, `step = ONE_DAY`, `outside_rth = false`, `include_corporate_actions = true` (ORCL's 254-bar pull was made without the flag; its dividends come from a separate 2-year pull with the flag on).

- `dates.txt`, `ORCL.txt`, `SPY.txt`, `IGV.txt`, `SMH.txt`: 254 daily closes, 11 Dec 2025 to 15 Dec 2026, unadjusted. 253 returns: 252 in the estimation window (12 Dec 2025 to 14 Dec 2026) plus the event day (15 Dec 2026).
- `dividends.csv`: cash dividends with an ex-date inside the estimation window, from IBKR `corp_actions`. Per the PREREG deviation, the return on each ex-date adds back the cash dividend.
- `event_window.csv`: closes for the event window (and 11 Dec) for every instrument, incl. the robustness and peer names. No ex-dividend date falls on 15 Dec for any of them.
- ^NDX is available on IBKR as index conid 416843 (NASDAQ, flagged `delayed: 900`; the daily bar ends 21:00 UTC, so the 15 Dec close is final). It is used directly; QQQ is recorded alongside as a check.
- 14 Dec ORCL close 98.60 matches run 1's after-hours note. The 11 Dec close 97.18 matches the PREREG's implied-move reference.
