# Data gates

**Status 22 Dec 2026: NOT FINAL.** G1 and parts of G4 and G5 are open. `PREREG.md` is not written up or locked until they close, because G1 to G5 decide the study's mode. No event-window return has been computed or read.

| Gate | Status | Evidence |
|---|---|---|
| **G1 timing** | **OPEN: 53 of 64 shown** | `data/releases.csv`. No release is shown at any time before 16:00 ET. Not shown: 11 Alphabet reports, 2023-02-02 to 2025-07-23 |
| **G2 guidance coverage** | **PASS: 64 of 64** | `data/capex_guidance_ledger.csv`, table below |
| **G3 group size** | **PASS** | 26 raise dates over 13 seasons; 15 no-change dates over 8 seasons |
| **G4 prices** | **OPEN: one check left** | No missing close at T or T+1. Second-source check of TXN and ADI not done |
| **G5 clashes** | **OPEN: four companies left** | `data/clashes.csv`. WDC, SNDK, AVGO and NVDA dates not yet sourced |
| **G6 power** | **3.3 points detectable** (limit 4.0) | `docs/capex_power.json` |
| **G7 time mix** | **Reported: strongly uneven** | Table below |

If G1 to G5 all pass, the mode is `CONFIRMATORY`. If any fails, it is `DESCRIPTIVE`.

## G1 timing

| Reporter | Shown | How |
|---|---|---|
| META | 16 of 16 | Company time stamp, 16:01 to 16:39 ET |
| AMZN | 16 of 16 | Company time stamp, 16:01 ET |
| MSFT | 16 of 16 | Company notice naming the exact date and "after the close of the market" |
| GOOGL | 5 of 16 | Company time stamp, 13:01 Pacific (16:01 ET), from Oct 2025 |

For the other 11, Alphabet's page gives a date only. The release PDFs checked (all but the first) were created between 09:49 and 15:50 ET that day, and its calls began at 16:30 or 17:00 ET. That fits an after-close release but does not prove one. The 8-K acceptance time settles it: `python -m src.timing`, which needs a contact in `SEC_USER_AGENT`.

## G2 coverage by type

R = numeric revision, F = first number, Q = words only, N = no full-year statement. No row is `NA`. A report can have more than one row.

| Reporter | Year | F | N | Q | R |
|---|---|---|---|---|---|
| AMZN | 2023 | 1 | 1 | 1 | 1 |
| AMZN | 2024 | 1 | 0 | 4 | 0 |
| AMZN | 2025 | 1 | 1 | 1 | 2 |
| AMZN | 2026 | 1 | 1 | 1 | 2 |
| GOOGL | 2023 | 0 | 1 | 5 | 0 |
| GOOGL | 2024 | 1 | 0 | 2 | 2 |
| GOOGL | 2025 | 1 | 0 | 2 | 3 |
| GOOGL | 2026 | 1 | 0 | 3 | 3 |
| META | 2023 | 1 | 0 | 1 | 4 |
| META | 2024 | 0 | 0 | 3 | 4 |
| META | 2025 | 1 | 0 | 2 | 3 |
| META | 2026 | 1 | 0 | 0 | 3 |
| MSFT | 2023 | 0 | 3 | 1 | 0 |
| MSFT | 2024 | 0 | 3 | 2 | 0 |
| MSFT | 2025 | 1 | 0 | 4 | 1 |
| MSFT | 2026 | 2 | 1 | 2 | 2 |

Sources: Microsoft and Alphabet call transcripts from their own sites, Meta releases (CFO outlook), Amazon releases plus the call remarks as transcribed by The Motley Fool (14 calls) and roic.ai (2 calls). Amazon publishes no transcript, so the words are the company's but the transcription is third-party.

**Coder agreement:** 88 of 88 codes equal, Cohen's kappa **1.00**. Read this with care. Both passes were the same language model, so they share blind spots, and kappa here measures consistency, not correctness. The two passes shared a scratch folder and one coder accidentally re-ran another's script; the files were checked afterwards (all quotes verbatim, no shared note text, five rows with different numbers but the same code). The 10-row hand check is the real test.

## G4 prices

- Closes exist for AVGO, MRVL, MU, NVDA, SPY, TXN and ADI at T and T+1 of all 45 events.
- Splits: AVGO 10:1 (2024-07-15) and NVDA 4:1 (2021-07-20) and 10:1 (2024-06-10) are in `corporate_actions_v2026-11.yaml`. No non-event one-day move above 40% appears in any series, so no split is left unadjusted.
- **Open:** TXN and ADI against a second source on 20 random non-event days (`data/price_check_days.csv`, seed 20261222). Nasdaq and Stooq both refused the connection from this session.

## G5 clashes so far

16 dates have a memory-company release (kind a), 12 a chip-company release (b) and 4 an FOMC decision (c). 14 of the 16 kind-a dates are in the regression sample.

- SK Hynix and Samsung release at about 08:00 to 09:00 Seoul time, which is the evening of T in New York. SK Hynix times come from its newsroom; Samsung dates from its newsroom listings, taken as 08:40 Seoul time (`data/samsung_dates.csv`). One Samsung date (1Q25) is not confirmed by a dated page; it does not create a clash on the usual schedule.
- MU, INTC, AMD and MRVL times come from their own sites. NVDA is not sourced yet either. It normally reports in late February, May, August and November, away from every event date; the same SEC run will confirm it.

## G6 power

- Noise ratio, 2016 to 2022 reporting dates against other days (83 dates): `CUS_MEM` 1.13, `CUS_GPU` 0.80, `GPU_MEM` 1.04. The larger of the ratio and 1.0 is used.
- Rejection rate at a true zero, nominal 5%: 5.5%, 4.5% and 4.9% for H1, H2 and H3.
- H1 power at p <= 0.05: 48% for a true effect of 2 points, 76% for 3, 91% for 4. The 80% point is **3.3 points**.

## G7 time mix

| Year | Cut | No change | Raise |
|---|---|---|---|
| 2023 | 3 | 8 | 1 |
| 2024 | 0 | 3 | 9 |
| 2025 | 0 | 3 | 8 |
| 2026 | 1 | 1 | 8 |

No year has only one type, but 8 of the 15 no-change dates are in 2023 and 25 of the 26 raise dates are in 2024 to 2026. **The contrast is therefore largely a comparison between years.** Robustness checks 4 and 5 (year effects, reshuffling within year) carry most of the weight on this point.
