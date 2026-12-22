# Data gates

**Revised 22 Dec 2026 (PREREG Revision 1): G1 to G5 pass, but the detectable effect under the full verdict rule is 4.5 points, above the 4.0 limit. The mode is `DESCRIPTIVE`.** The first version used the p-value alone (3.3 points) and gave `CONFIRMATORY`. No event-window return has been computed or read.

| Gate | Result | Evidence |
|---|---|---|
| **G1 timing** | **PASS: 64 of 64** | SEC 8-K acceptance times, `data/releases.csv` and `data/sec_8k_202.csv`; earliest 16:01 ET |
| **G2 guidance coverage** | **PASS: 64 of 64** | `data/capex_guidance_ledger.csv` |
| **G3 group size** | **PASS** | 26 raise dates over 13 seasons; 15 no-change dates over 8 seasons |
| **G4 prices** | **PASS** | No missing close at T or T+1; splits covered; TXN and ADI equal Nasdaq on all 20 test days |
| **G5 clashes** | **PASS (flagged)** | `data/clashes.csv`: 21 dates of kind (a), 12 of kind (b), 4 of kind (c) |
| **G6 power** | **ABOVE LIMIT: 4.5 points** (limit 4.0); 3.3 on the p-value alone | `docs/capex_power.json` |
| **G7 time mix** | **PASS (reported): strongly uneven** | Table below |

## G1 timing

Every one of the 64 releases has an 8-K (item 2.02) accepted by SEC between 16:01 and 16:47 ET on the event date, so each came after the 16:00 close and before the next open. No release is excluded. Nigel ran `src/timing.py` with his own contact and committed the output. Company time stamps (Meta, Amazon, five Alphabet releases) and Microsoft's "after the close of the market" notices agree.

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
- TXN and ADI: unadjusted closes compared with Nasdaq's own history on 20 random non-event days (`data/price_check_days.csv`, seed 20261222). Largest difference: 0.00%.
- One event-window price *level* was seen in passing: the first line of the Nasdaq file shows TXN's close on 2026-11-05. No return was formed from it, and TXN is only a control.

## G5 clashes

21 dates have a memory-company release between the close of T and the close of T+1 (kind a), 12 a chip-company release (b) and 4 an FOMC decision (c). 19 of the 21 kind-a dates are in the regression sample: 14 raise and 5 no-change.

- SK Hynix and Samsung release at about 08:00 to 09:00 Seoul time, which is the evening of T in New York. SK Hynix times come from its newsroom; Samsung dates from its newsroom listings, taken as 08:40 Seoul time (`data/samsung_dates.csv`). One Samsung date (1Q25) is not confirmed by a dated page; it does not create a clash on the usual schedule.
- MU, WDC, SNDK, NVDA, AVGO, MRVL, AMD and INTC: SEC acceptance times, cross-checked with company sites for MU, INTC, AMD and MRVL. WDC appears on five event dates and SNDK on one; together they add five dates to the kind-a list.

## G6 power

- Noise ratio, 2016 to 2022 reporting dates against other days (83 dates): `CUS_MEM` 1.13, `CUS_GPU` 0.80, `GPU_MEM` 1.04. The larger of the ratio and 1.0 is used.
- Rejection rate at a true zero, nominal 5%: 5.5%, 4.5% and 4.9% for H1, H2 and H3. Chance that Romano-Wolf at 0.10 rejects anything when all three effects are zero: 9.7%.
- The H1 test with calendar-year fixed effects (stability check 4) rejects 4.2% of the time at a true zero, nominal 5%.
- 80% point for H1, by how much of the rule must hold:

| Rule | 2 pts | 3 pts | 4 pts | 5 pts | Detectable effect |
|---|---|---|---|---|---|
| Raw p <= 0.05 only (old figure) | 47.6% | 75.5% | 90.8% | 96.6% | **3.3** |
| Plus Romano-Wolf p <= 0.10 | 44.8% | 74.4% | 90.1% | 96.2% | 3.4 |
| Plus stability checks 1 to 3 | 43.1% | 74.0% | 90.0% | 96.2% | 3.4 |
| **Plus check 4: full rule, H1 SUPPORTED** | 27.7% | 52.1% | 73.3% | 86.1% | **4.5** |

- The simulated effect sits in custom silicon, so H3 always has a true effect of zero. **H3 power is not estimated.**

## G7 time mix

| Year | Cut | No change | Raise |
|---|---|---|---|
| 2023 | 3 | 8 | 1 |
| 2024 | 0 | 3 | 9 |
| 2025 | 0 | 3 | 8 |
| 2026 | 1 | 1 | 8 |

No year has only one type, but 8 of the 15 no-change dates are in 2023 and 25 of the 26 raise dates are in 2024 to 2026. **The contrast is therefore largely a comparison between years.** Stability check 4 (calendar-year fixed effects) now guards the verdict against this; robustness check 5 reshuffles within year. 2023 and 2026 each allow only 9 shuffles.
