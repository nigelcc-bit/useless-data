Version: v3, 2026-12-25

# Results — testing-nasdaq-bear-trap

**v3 splits one label by index.** "No return edge after a reclaim" stays killed for the S&P 500 only. For the Nasdaq it is now **inconclusive**: 36 cases could only find an edge of about 11 points at 120 days. See [What the return tests rule out](#what-the-return-tests-rule-out-v3-25-dec-2026).

**v2 changes two labels, not a number.** The reclaim and retest rates were listed as Supported with no baseline. Set against the study's own simulated paths they are **prior only**: base rates, mostly what chance produces. See [`REVISIONS.md`](REVISIONS.md); v1 is in [`versions/v1/`](versions/v1/RESULTS.md), v2 in [`versions/v2/`](versions/v2/RESULTS.md).

Run: 2026-11-10
Last updated: 2026-12-25 (v3: return edge split by index, Nasdaq now inconclusive)

**Status (2026-12-01):** Study 1's historical tests are full-data and final (the 10 Nov 2026 run in [`docs/Study1_Bear_Trap_Full_Report.md`](docs/Study1_Bear_Trap_Full_Report.md); see the 2026-12-01 revision below). Only the live 2026 case is interim, open until 2027-05-04. The Tier 1 table below was filled in on 2026-12-25 (v2).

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

## Tier 1: results (v2, 25 Dec 2026)

v1 listed these as pending. A, B and C were run on the full clean data and committed on 14 Nov 2026 (`4bc34ee`); this file was never updated. Nothing was re-run for v2.

| Study | Pre-reg | Decision under its own kill rule | Results |
|---|---|---|---|
| A Null models | [`PREREG/A_null_models.md`](PREREG/A_null_models.md) | **Reclaim rate: chance level in both indices. Retest rate: chance level in the Nasdaq, above chance in the S&P.** See below | [`results/A_null_models/results.md`](results/A_null_models/results.md) |
| B Second sweep | [`PREREG/B_second_sweep.md`](PREREG/B_second_sweep.md) | **Kill rule fires:** 0 of 12 tests pass, and every 120-day interval includes the pool mean. Waiting for the second sweep has no return edge | [`results/B_second_sweep/results.md`](results/B_second_sweep/results.md) |
| C Survival | [`PREREG/C_survival.md`](PREREG/C_survival.md) | **Kill rule fires for the Nasdaq** (p 0.364: the decay of retest risk is volatility-driven). **Not for the S&P** (p 0.001) | [`results/C_survival/results.md`](results/C_survival/results.md) |
| D Panel | [`PREREG/D_panel.md`](PREREG/D_panel.md) | **Not scored here.** Result files exist (committed 14 Nov 2026, `ebbe99b`) but were never added to the Tier 1 summary, which covers 18 of 20 tests | [`results/D_panel/results.md`](results/D_panel/results.md) |

All 18 tests, copied from [`results/TIER1_SUMMARY.md`](results/TIER1_SUMMARY.md):

| study | test | p | within_alpha | within_study_sig | bh_tier1_q05 |
|---|---|---|---|---|---|
| A | NDX reclaim_rate vs block null | 0.2834 | 0.0125 | False | False |
| A | NDX retest_rate vs block null | 0.3992 | 0.0125 | False | False |
| A | SPX reclaim_rate vs block null | 0.4870 | 0.0125 | False | False |
| A | SPX retest_rate vs block null | 0.0040 | 0.0125 | True | True |
| B | NDX B1 r20 | 0.1076 | 0.0042 | False | False |
| B | NDX B1 r60 | 0.1258 | 0.0042 | False | False |
| B | NDX B1 r120 | 0.1002 | 0.0042 | False | False |
| B | NDX B2 r20 | 0.2712 | 0.0042 | False | False |
| B | NDX B2 r60 | 0.6248 | 0.0042 | False | False |
| B | NDX B2 r120 | 0.7420 | 0.0042 | False | False |
| B | SPX B1 r20 | 0.0338 | 0.0042 | False | False |
| B | SPX B1 r60 | 0.3414 | 0.0042 | False | False |
| B | SPX B1 r120 | 0.1806 | 0.0042 | False | False |
| B | SPX B2 r20 | 0.4514 | 0.0042 | False | False |
| B | SPX B2 r60 | 0.2932 | 0.0042 | False | False |
| B | SPX B2 r120 | 0.1738 | 0.0042 | False | False |
| C | NDX retest curve vs null (log-rank) | 0.3638 | 0.0250 | False | False |
| C | SPX retest curve vs null (log-rank) | 0.0007 | 0.0250 | True | True |

### Study A: are the reclaim and retest rates more than chance?

The engine was run on 500 simulated price paths per index that keep the ups and downs of real returns but have no memory of past price levels. Copied from `results/A_null_models/results.md`:

| index | metric | observed | null_mean | null_lo | null_hi | p | bonferroni_sig |
|---|---|---|---|---|---|---|---|
| NDX | reclaim_rate | 0.860 | 0.792 | 0.658 | 0.911 | 0.283 | False |
| NDX | retest_rate | 0.722 | 0.648 | 0.459 | 0.807 | 0.399 | False |
| SPX | reclaim_rate | 0.779 | 0.748 | 0.643 | 0.840 | 0.487 | False |
| SPX | retest_rate | 0.791 | 0.637 | 0.509 | 0.750 | 0.004 | True |

In plain numbers:
- **Reclaim, Nasdaq:** 86% observed, 79% on simulated paths (p 0.283).
- **Reclaim, S&P:** 78% observed, 75% on simulated paths (p 0.487).
- **Retest, Nasdaq:** 72% observed, 65% on simulated paths (p 0.399).
- **Retest, S&P:** 79% observed, 64% on simulated paths (p 0.004).

**Study A's kill rule, part by part:**

| Rule (from `PREREG/A_null_models.md`) | Nasdaq | S&P | Outcome |
|---|---|---|---|
| Retest rates inside the block null (p > 0.0125): retire "retests are the norm" as a market-structure claim | **Inside** (0.399) | **Outside** (0.004) | **Fires for the Nasdaq only.** The rule names both indices, so it is not met in full |
| Reclaim rate above the null in both indices: support carries short-horizon mean reversion | Inside (0.283) | Inside (0.487) | **Does not fire** |

**The S&P retest excess is fragile.** It passes the pre-registered test, but its size depends on how the fake paths are built. The other four models are descriptive under the pre-registration:

| index | model | metric | observed | null_mean | null_lo | null_hi | excess | p |
|---|---|---|---|---|---|---|---|---|
| NDX | block | reclaim_rate | 0.860 | 0.792 | 0.658 | 0.911 | 0.069 | 0.283 |
| NDX | block | retest_rate | 0.722 | 0.648 | 0.459 | 0.807 | 0.074 | 0.399 |
| NDX | garch | reclaim_rate | 0.860 | 0.762 | 0.586 | 0.936 | 0.098 | 0.279 |
| NDX | garch | retest_rate | 0.722 | 0.626 | 0.389 | 0.820 | 0.097 | 0.391 |
| NDX | gbm | reclaim_rate | 0.860 | 0.735 | 0.628 | 0.837 | 0.125 | 0.020 |
| NDX | gbm | retest_rate | 0.722 | 0.710 | 0.560 | 0.835 | 0.012 | 0.934 |
| NDX | iid | reclaim_rate | 0.860 | 0.680 | 0.557 | 0.804 | 0.180 | 0.008 |
| NDX | iid | retest_rate | 0.722 | 0.694 | 0.533 | 0.833 | 0.029 | 0.747 |
| NDX | msvol | reclaim_rate | 0.860 | 0.695 | 0.559 | 0.815 | 0.166 | 0.008 |
| NDX | msvol | retest_rate | 0.722 | 0.700 | 0.536 | 0.846 | 0.022 | 0.866 |
| SPX | block | reclaim_rate | 0.779 | 0.748 | 0.643 | 0.840 | 0.031 | 0.487 |
| SPX | block | retest_rate | 0.791 | 0.637 | 0.509 | 0.750 | 0.154 | 0.004 |
| SPX | garch | reclaim_rate | 0.779 | 0.751 | 0.636 | 0.858 | 0.028 | 0.631 |
| SPX | garch | retest_rate | 0.791 | 0.641 | 0.487 | 0.775 | 0.150 | 0.036 |
| SPX | gbm | reclaim_rate | 0.779 | 0.730 | 0.647 | 0.812 | 0.049 | 0.244 |
| SPX | gbm | retest_rate | 0.791 | 0.716 | 0.611 | 0.806 | 0.075 | 0.140 |
| SPX | iid | reclaim_rate | 0.779 | 0.670 | 0.571 | 0.770 | 0.109 | 0.036 |
| SPX | iid | retest_rate | 0.791 | 0.692 | 0.576 | 0.802 | 0.099 | 0.068 |
| SPX | msvol | reclaim_rate | 0.779 | 0.697 | 0.602 | 0.792 | 0.082 | 0.088 |
| SPX | msvol | retest_rate | 0.791 | 0.686 | 0.560 | 0.794 | 0.105 | 0.076 |

For the S&P retest rate, p runs from 0.004 (block) to 0.140 (gbm).

Verified before the full run (original note): Appendix B #33–43 exact match on 2019–2026 NDX mirror; four scripts smoke-tested on that slice / synthetic panel only.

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

Verdicts (full data; the two rate rows relabelled in v2, the return row split in v3):

| Test | Verdict |
|---|---|
| Forward returns after a reclaim beat drawdown-matched days, S&P 500 | **Killed**: edges of 2, 3 and 5 points at 20, 60 and 120 days are ruled out (H0 not rejected at any of 36 tests) |
| Forward returns after a reclaim beat drawdown-matched days, Nasdaq | **Inconclusive** (v3; v2: Killed). H0 not rejected either, but 36 cases are too few to rule out a useful edge |
| Broken lows are usually reclaimed within 10 days | **Prior only** (v1: Supported): 86% Nasdaq, 78% S&P. True as a base rate, but simulated paths with no support levels give 79% and 75% |
| Reclaims are usually followed by a retest within 60 days | **Prior only** (v1: Supported): 72% Nasdaq, 79% S&P. Simulated paths give 65% and 64%; only the S&P is above chance, and that is fragile |

## What the return tests rule out (v3, 25 Dec 2026)

Descriptive, run after the results were known, by `src/kill_power_check.py` (output: `results/N01_power/kill_power_check.csv`). It re-runs no pre-registered test. **The smallest edges that matter (2, 3 and 5 points) were chosen after the results were known.** Gap = return after a reclaim minus the drawdown-matched average.

| Index | Days | Gap | 90% range | Smallest edge that matters | Chance of finding it | Edge found 80% of the time | Ruled out? |
|---|---|---|---|---|---|---|---|
| S&P 500 (67 cases) | 20 | -0.2 | **-1.5 to +1.1** | 2 points | **82%** | 1.9 | Yes |
| S&P 500 | 60 | +0.1 | **-1.8 to +2.1** | 3 points | **82%** | 2.9 | Yes |
| S&P 500 | 120 | +0.1 | **-2.9 to +3.2** | 5 points | **85%** | 4.6 | Yes |
| Nasdaq (36 cases) | 20 | -0.1 | -2.3 to +2.2 | 2 points | **43%** | 3.4 | No |
| Nasdaq | 60 | -0.4 | -5.5 to +4.7 | 3 points | **25%** | 7.6 | No |
| Nasdaq | 120 | +1.6 | **-5.9 to +9.0** | 5 points | **30%** | **11.2** | No |

- **S&P 500: a real kill, for edges of this size.** Smaller edges are not ruled out.
- **Nasdaq: unproven, not revived.** The gap is near zero, but the test would miss a 5-point edge at 120 days about 70% of the time.
- **Overlap.** Cases close together share returns, so these ranges are somewhat too narrow. Resampling whole calendar years gives -3.4 to +4.0 for the S&P at 120 days, which still rules out 5 points, and -7.0 to +11.3 for the Nasdaq.

Kill basis: ud-testing-nasdaq-bear-trap-reclaim-returns | smallest effect that matters 2, 3 and 5 points at 20, 60 and 120 days | 90% range -2.9 to +3.2 points at 120 days | chance of finding it 82%, 82% and 85%
Kill basis: ud-testing-nasdaq-bear-trap-reclaim-nasdaq | smallest effect that matters 2, 3 and 5 points at 20, 60 and 120 days | 90% range -5.9 to +9.0 points at 120 days | chance of finding it 43%, 25% and 30%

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

