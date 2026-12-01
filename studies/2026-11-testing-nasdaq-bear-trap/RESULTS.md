# Results — testing-nasdaq-bear-trap

Run: 2026-11-10
Last updated: 2026-12-01 (live 2026 case scored, FINDINGS brought to full-data verdicts)

**Status (2026-12-01):** Study 1's historical tests are full-data and final (the 10 Nov 2026 run in [`docs/Study1_Bear_Trap_Full_Report.md`](docs/Study1_Bear_Trap_Full_Report.md); see the 2026-12-01 revision below). Only the live 2026 case is interim, open until 2027-05-04. The Tier 1 extensions table below is unchanged.

**Status (original, 2026-11-10, kept):** interim (not final). Tier 1 code filed; **no full-data Tier 1 result yet**.

Date every revision; keep the original text.

## Study 1 (Claude chat) — filed, not programme-final

| Field | Value |
|---|---|
| Write-up | [`docs/Study1_Bear_Trap_Full_Report.md`](docs/Study1_Bear_Trap_Full_Report.md) |
| Run date | 10 Nov 2026 (write-up compiled 13 Nov 2026) |
| Primary result | H0 not rejected — reclaim returns ≈ drawdown-matched; min placebo p = 0.09 over 36 tests |
| Reclaim rates | Nasdaq 86% (37/43); S&P 78% (67/86) within 10 days (N=120) |
| Retest rates | Nasdaq 72%; S&P 79% within 60 days |
| Repo ledger | engine fixtures in `tests/fixtures/`; full 43+86 regression pending clean CSVs |

## Tier 1 — pre-registered, not yet run on full data

| Study | Pre-reg | Decision | Date |
|---|---|---|---|
| A Null models | [`PREREG/A_null_models.md`](PREREG/A_null_models.md) | *pending clean data + run* | — |
| B Second sweep | [`PREREG/B_second_sweep.md`](PREREG/B_second_sweep.md) | *pending* | — |
| C Survival | [`PREREG/C_survival.md`](PREREG/C_survival.md) | *pending* | — |
| D Panel | [`PREREG/D_panel.md`](PREREG/D_panel.md) | *pending* | — |
| Tier BH (20 tests) | [`PREREG/README.md`](PREREG/README.md) | *pending* → `results/TIER1_SUMMARY.md` | — |

Verified before full run: Appendix B #33–43 exact match on 2019–2026 NDX mirror; four scripts smoke-tested on that slice / synthetic panel only.

## 2026-12-01: full-data verdicts (from docs/Study1_Bear_Trap_Full_Report.md, same 10 Nov run)

The Study 1 rows above were filed as interim. Study 1 was run on full data on 10 Nov 2026 (Nasdaq 100 from 1985, S&P 500 from 1950; primary specification N = 120, K = 10), so its historical tests are recorded here as full-data and final. Nothing was re-run; the numbers below are copied verbatim from the report (bold markers removed), with the report's line numbers. The interim text above is kept unchanged.

| Report line | Verbatim (bold removed; table cells joined with "; ") |
|---|---|
| 47 | Nasdaq 100: 86% of breaks (37 of 43) were reclaimed within 10 trading days. |
| 48 | S&P 500: 78% (67 of 86). |
| 49 | Most reclaims are followed by a retest. Within 60 trading days, price closed below the low of the break in 72% of Nasdaq cases and 79% of S&P cases. |
| 51 | Nasdaq 120-day return: +11.6%, against +10.0% for all days 5-20% below their high (p = 0.32). |
| 52 | S&P 120-day return: +3.7% against +3.6% (p = 0.46). |
| 53 | Across 12 definitions and 3 horizons (36 tests), the smallest p-value is 0.09. Nothing is significant, before or after allowing for the number of tests. |
| 287 | Retest of sweep low within 60 days; 72% (26 of 36 with data); 79% (53 of 67) (table 7.2; columns: Measure; Nasdaq 100; S&P 500) |
| 298 | 120 days; +11.6%; +10.0%; +8.0%; 0.32; +3.7%; +3.6%; +4.4%; 0.46 (table 7.3; columns: Horizon; Nasdaq after reclaim; Nasdaq drawdown-matched; Nasdaq all days; Nasdaq p; S&P after reclaim; S&P drawdown-matched; S&P all days; S&P p) |

Verdicts (full data, final):

| Test | Verdict |
|---|---|
| Forward returns after a reclaim beat drawdown-matched days | Killed: no forward-return edge (H0 not rejected at any of 36 tests) |
| Broken lows are usually reclaimed within 10 days | Supported: 86% Nasdaq, 78% S&P |
| Reclaims are usually followed by a retest within 60 days | Supported: 72% Nasdaq, 79% S&P |

## Live 2026 case: interim scoring (1 Dec 2026)

**Status:** interim. valid_until: 2027-05-04 (120 trading days after the reclaim).

Data: Yahoo Finance ^NDX daily closes, downloaded 1 Dec 2026, through 2026-11-30. Rules are the engine's (`src/events.py`, Study 1 Appendix A), counted in trading days after the reclaim day r; the day-60 and day-120 dates use the Nasdaq exchange calendar (`pandas_market_calendars`, identical to NYSE here; it matches every trading day in the data through 2026-11-30).

| Input | Value (verified from the closes) |
|---|---|
| Break | 2026-11-05, close 26,629.81 (support level 27,192.31, set 2026-07-29) |
| Sweep low S | 26,629.81 |
| Reclaim r | 2026-11-09, close 27,907.63 |
| 120-day high H | 31,224.47 (2026-10-06) |
| Trading days after the reclaim scored so far | 14 (through 2026-11-30) |
| Day 60 after the reclaim | 2027-02-05 |
| Day 120 after the reclaim | 2027-05-04 |

| Outcome (rule) | Result through 2026-11-30 | Status |
|---|---|---|
| Retest: a close below S within 60 days | First close below the 26,629.81 sweep low on 2026-11-19 (26,517.05); lowest close 25,028.98 on 2026-11-20 | YES (settled) |
| Further 10%+ drop: worst close within 60 days at least 10% below the reclaim close | Lowest close 25,028.98 is -10.3% from the 27,907.63 reclaim close | YES (settled) |
| 20% drawdown: a close at or below 0.8 x H (24,979.58) within 120 days | Not triggered on closes: min close 25,028.98 (-19.84% from H). The intraday low of 24,910.48 on 2026-11-20 is below the threshold, but the rule uses closes | OPEN until 2027-05-04 |
| Regained the 120-day high: a close at or above 31,224.47 within 120 days | Not yet: highest close since the reclaim 28,374.25 (2026-11-11) | OPEN until 2027-05-04 |

Note: a reclaim that retests and then falls a further 10% matches the deeper-leg pattern Study 2 found when CAPE was above 30 (report line 460: "CAPE above 30 (70% further drop, 9 episodes)"). This is one case, not evidence; it does not change any verdict above.

