# PREREG: capex, who gets paid

**Date frozen:** 22 Dec 2026. **Mode: `CONFIRMATORY`.** Stage 1 (design) only: no return from T to T+5 of any sample event has been computed or read.

**Governing rules:** repository root `RESEARCH_PROTOCOL.md` and `RESEARCH_REVISIONS.md`. This text is not edited after the lock. Deviations are numbered D1, D2, ... in the study's `REVISIONS.md` and repeated in `RESULTS.md`.

## 1. Question, mechanism, scope

> On the trading day after Microsoft, Alphabet, Amazon or Meta raises its capex plan, does a custom-silicon basket outperform memory, compared with reporting days when plans did not change?

**Why it might, either way:**
- **Custom silicon gains most:** capex growth goes disproportionately to in-house accelerators, so AVGO and MRVL benefit.
- **Memory gains most:** every accelerator needs HBM and supply is tight, so extra capex raises memory prices and MU benefits.
- **Neither:** the news is already in prices, or it lifts all AI hardware equally.

Both directions have a mechanism, so **every test is two-sided**.

**Background, relayed and unverified:** a JPMorgan 2027 semiconductor note, seen only through press summaries, favours custom silicon and names no memory or GPU maker among its top picks. I/O Fund argues that HBM trade ratios will tighten DRAM supply. Neither made a claim about next-day returns.

**Related results in this repo, cited and not redone:** `ud-flush-or-regime-h4-driver-rotation` (what drove AI-stock losses changed between October and November 2026), `ud-flush-or-regime-h2-seesaw` (supplier-buyer splits do not reliably reverse) and `ud-mu-regime-read-regime-change` (Micron in a high-volatility phase since August 2025).

**This study cannot say** whether JPMorgan's 87% capex forecast is right, which group earns more, or which will do better in 2027.

## 2. Fixed design

| Item | Definition |
|---|---|
| Reporters | MSFT, GOOGL, AMZN, META |
| Sample | Quarterly reports released from 1 Jan 2023 to 5 Nov 2026: 64 reports, 45 event dates, 16 seasons. The start is the first season after ChatGPT's launch. No other start date is tried. |
| Event date T | US trading date of an after-close release. Same-evening reporters form **one** event. |
| Outcome window | Close of T to close of T+1 |
| Custom silicon | Equal-weight AVGO, MRVL |
| Memory | MU |
| GPU | NVDA |
| Controls | SPY, and an equal-weight pair of broad chip names, TXN and ADI |
| Abnormal return | Each leg minus its fitted value from a regression with intercept on SPY and the control pair over the estimation window. At least 100 valid days. |
| Estimation window | **The 120 most recent non-event trading days ending at or before T-6** (disclosure 2 below) |
| Outcomes | `CUS_MEM` = custom minus memory; `CUS_GPU` = custom minus GPU; `GPU_MEM` = GPU minus memory. Percentage points, abnormal, simple daily returns on adjusted closes. |
| Regressor | `RAISE` = 1 if the event signal is +1, 0 if it is 0. Dates with signal -1 (cuts) are left out of the regressions and listed. |
| Model | `outcome = a + b * RAISE + e`, weighted by the inverse of the outcome's residual variance (n - 3 degrees of freedom) in the same window |
| Clusters | Earnings season = calendar quarter of the release |

`b` is the extra relative move on raise days compared with no-change days.

**Choices disclosed:**
- The baskets were chosen in December 2026 with knowledge of how these stocks have done. JPMorgan's pick list is not used because it was chosen with hindsight.
- MU is one stock. AVGO and MRVL have large non-custom businesses.
- `RAISE` measures a change in guidance, not a surprise against expectations. Expected raises push `b` toward zero.
- Capex news arrives with revenue, cloud growth and margins. `b` is an association with raise days, not a causal effect of capex.
- SPY contains the reporters.

### Design changes made during Stage 1

All were made before any event-window return was computed.

1. **Calendar-year rule (codebook rule C9), added after coding pass 1 was complete.** Both coders had recorded Microsoft's dollar guidance for *calendar* 2026 in their notes but written no row, because the codebook named only fiscal years. C9 treats a calendar-year number as a full-year statement for its own target year. **Both passes then applied C9 separately and gave the same three rows and codes:** 2026-04-29 first number, 190 (+1); 2026-07-29 re-stated to 175 for a lease reclassification, unchanged like for like (0); 2026-10-28 cut to 170 (-1). It applies to no other reporter, because the other three have calendar fiscal years. **It changes one event:** 2026-10-28 goes from no change to a cut and so leaves the regression sample.
2. **120 non-event-day window.** The brief asked for the 120 trading days ending at T-6. Returns dated T to T+5 of sample events are locked in Stage 1 and would put earlier event reactions into the normal-return model, so they are excluded. Applied to a literal 120-day span, that leaves **4 of the 45 events** below the 100-day minimum. The window therefore takes the 120 most recent days that are not event days. It reaches back at most 143 trading days and is identical in both stages.
3. **Extra robustness check (number 9 in section 7).** Word-only (Type Q) codes are set to zero. `RESEARCH_PROTOCOL.md` rule 8 asks for judgment inputs to be tested with and without, and Type Q rows are the most judgment-based.
4. **Romano-Wolf replaces Benjamini-Hochberg** for H1 to H3, on Nigel's instruction and under `RESEARCH_PROTOCOL.md` rule 5, because the three tests are linked. Power and reachability were rerun with it. The switch came after a first power run with Benjamini-Hochberg in the verdict rule; the detectable effect on raw p was 3.3 points before and after.

## 3. Signal coding

Ledger: `data/capex_guidance_ledger.csv`, one row per reporter, report and target year. The full rules are in `docs/capex_codebook.md`, which is part of this pre-registration. Only full-year statements count.

For each target year, first match wins:

1. **Type R, numeric revision.** Midpoint against the same company's last midpoint for the same target year and definition. Up more than 1% is +1, down more than 1% is -1, otherwise 0. "About X", "at least X" and "more than X" use X. A narrowed range is coded on its midpoint, whatever the press called it.
2. **Type F, first number for a year.** New midpoint minus the preceding year (actual, or latest guide if unfinished), compared with the preceding year's own dollar increase. More than 10% larger is +1, more than 10% smaller is -1, otherwise 0.
3. **Type Q, words only.** Explicitly higher than the company's last statement for that year is +1, explicitly lower is -1, reaffirmed or unclear is 0. Growth in general is 0 unless it changes an earlier statement.
4. **Type N, no full-year statement:** 0, flagged.
5. A changed definition with no like-for-like figure is `NA`.

Reporter code = sign of the sum of its codes. Event signal = sign of the sum of reporter codes that evening, ignoring `NA`. No row is `NA` and no event is dropped.

**Two passes.** Two language-model runs in separate contexts coded all rows from source documents only. Both raw passes are in `data/coding/`. **Agreement: 88 of 88 codes, Cohen's kappa 1.00**, so no disagreement had to be resolved.
- Both coders were the same model, so kappa measures consistency, not correctness.
- They may remember market reactions from training: the coding is source-restricted but **not truly blind** (`JUDGMENT_CODED_POST_OUTCOME`).
- The coders shared a scratch folder, and one accidentally re-ran the other group's script. The files were checked afterwards: every quote is verbatim, no note text is shared, and five rows have different inputs but equal codes.
- Two Alphabet actuals that no call states were filled for both passes from Alphabet's cash flow statements.
- Ten random rows (seed 20261222) are in `docs/capex_signal_spotcheck.md` for Nigel's hand check, which was not complete at the lock. An error found there is a numbered deviation.

## 4. Data and gates

Prices: `data/processed/adj_close.parquet` (Yahoo, to 5 Nov 2026) and `data/controls_adj_close.csv` (TXN and ADI, same ingest code). The last event is 29 Oct 2026, so T+5 is 5 Nov 2026 and no later US close is needed. Full evidence: `docs/capex_data_gates.md`.

| Gate | Result |
|---|---|
| G1 timing | **PASS.** 64 of 64 releases have an SEC 8-K acceptance time after 16:00 ET (16:01 to 16:47). None excluded. |
| G2 coverage | **PASS.** 64 of 64 reporter-quarters traced to a source document. Amazon publishes no call transcript, so its call remarks come from third-party transcriptions. |
| G3 group size | **PASS.** 26 raise dates over 13 seasons, 15 no-change dates over 8 seasons. |
| G4 prices | **PASS.** No missing close at T or T+1. Splits covered. TXN and ADI equal Nasdaq on 20 random non-event days. |
| G5 clashes | **PASS, flagged.** 21 event dates with (a) a memory-company release, 12 with (b) a chip-company release, 4 with (c) an FOMC decision. 19 of the 21 kind-a dates are in the regression sample: 14 raise, 5 no-change. |
| G6 power | **PASS.** Smallest H1 effect detected 80% of the time: **3.3 points** (3.4 if the Romano-Wolf condition must hold too). |
| G7 time mix | **Reported.** 2023: 3 cuts, 8 no-change, 1 raise. 2024: 3 and 9. 2025: 3 and 8. 2026: 1 cut, 1 no-change, 8 raise. |

**G7 consequence.** 25 of the 26 raise dates are in 2024 to 2026 and 8 of the 15 no-change dates are in 2023. **The contrast is partly a comparison between years.** `RESULTS.md` must say so next to the headline.

**Mode rule, fixed in the brief before any power number was seen:** `CONFIRMATORY` if G1 to G5 pass and the detectable effect is 4.0 points or less, otherwise `DESCRIPTIVE`. Result: **`CONFIRMATORY`**.

**Event-return guard.** The price loader raises an error for any return dated T to T+5 of a sample event unless this file is locked and `--stage2` is passed. Tests cover each day and each missing key.

**G6 method.** Residuals from 800 non-event days, 2023 to 2026, standardised, drawn in season blocks, and scaled to each event's own residual SD. The CUS_MEM scale is multiplied by 1.13, the ratio of residual SD on 83 reporting dates in 2016 to 2022 to other days in those years (0.80, so 1.0, for CUS_GPU; 1.04 for GPU_MEM). 2,000 simulations for each effect from 0 to 8 points through the section 6 test with 9,999 draws. Rejection at a true zero, nominal 5%: 5.5%, 4.5% and 4.9% for H1, H2 and H3. Family-wise rejection at a true zero, nominal 10%: 9.7%.

### Known before the lock

- **Stock performance.** From 30 Dec 2022 to 20 Oct 2026 the adjusted price change was MU +1,720%, NVDA +1,386%, MRVL +558%, AVGO +529%, ADI +157%, SPY +111% and TXN +87%. Memory and GPU far outran custom silicon over the whole period.
- **Earlier results in this repo** on the October and November 2026 AI selloffs, including the 5 Nov 2026 fall, which is day T+5 of the last event.
- **The price file already sat in the repo**, event days included.
- **One event-window price level was seen in passing:** TXN's close on 5 Nov 2026, from the first line of the Nasdaq file. No return was formed from it.

The lock therefore shows that the design was fixed, not that nobody knew the market history.

## 5. Hypotheses

Confirmatory family, exactly three tests:

| ID | Statement | Statistic |
|---|---|---|
| **H1 (primary)** | On raise days custom silicon gains on memory, relative to no-change days | `b` in `CUS_MEM` |
| H2 | On raise days custom silicon gains on GPUs, relative to no-change days | `b` in `CUS_GPU` |
| H3 | On raise days GPUs gain on memory, relative to no-change days | `b` in `GPU_MEM` |

The three are linked (roughly H1 = H2 + H3), so they are **not** three independent pieces of evidence. H1 alone carries the headline. H2 and H3 can never rescue it and are never described as confirming it.

**Signal check M1** (in the ledger, outside the family): does an equal-weight basket of NVDA, AVGO, MRVL and MU beat SPY by more on raise days than on no-change days? Raw excess return, weighted by the inverse of its variance in the same window, same bootstrap. If its 95% interval includes zero, the results must say that the signal itself was not shown to move AI hardware, so a null H1 may reflect a weak signal.

## 6. Inference

- **Test.** Weighted least squares with a restricted wild cluster bootstrap-t: impose `b = 0`, multiply the restricted residuals by Webb six-point weights drawn by season, recompute the cluster-robust t (CR1) each time. 9,999 draws, seed 20261222. Two-sided p = (1 + number of |t*| at or above |t|) / 10,000.
- **Interval.** 95%, by inverting the same test.
- **Multiple testing: Romano-Wolf stepdown for H1 to H3**, on the same restricted bootstrap draws, with the same season weights in every draw for all three tests. Order the hypotheses by |t|. The adjusted p at each step is (1 + number of draws whose largest |t*| among the hypotheses still in play is at or above that |t|) / 10,000, and it may not fall from one step to the next.
- **Reported for every regression test:** estimate, interval, raw p, number of dates and seasons, and largest single-date weight, plus the Romano-Wolf p for H1 to H3. The largest `CUS_MEM` weight is 6.3% of the total.
- `core/stats/wild_cluster_bootstrap.py` is not used: its docstring says the null is imposed, but it resamples around the estimated beta. `core/stats/romano_wolf.py` is not used: it simulates equicorrelated normals instead of using bootstrap draws.

**Verdict for each hypothesis, first match wins:**

| Verdict | Condition | `FINDINGS.md` value |
|---|---|---|
| 1. DESCRIPTIVE ONLY | Mode is `DESCRIPTIVE` | `prior-only` |
| 2. FRAGILE | Raw p <= 0.05 and Romano-Wolf p <= 0.10, but any stability check fails | `weak` |
| 3. SUPPORTED | Same p conditions, `b` above 0, all stability checks pass | `supported` |
| 4. OPPOSITE SIGN | Same p conditions, `b` below 0, all stability checks pass | `killed` |
| 5. NOT RESOLVED | Everything else | `inconclusive` |

**Stability checks (all three needed):**
1. `b` keeps its sign when each season is dropped in turn.
2. Raw p stays at or below 0.10 when the single most influential date is dropped. Influence is the exact change in `b` when a date is deleted.
3. `b` keeps its sign when the kind-a clash dates are dropped (12 raise and 10 no-change dates remain).

**Every verdict can happen.** `docs/capex_verdict_reachability.md` runs simulated data with the real event structure through the real verdict function. All five rows are reached. FRAGILE needs an uneven effect: 0.5% of runs for an even 3-point effect, 28.7% when the same average effect sits only on memory-clash dates.

## 7. Robustness

Fixed list, all reported, none can upgrade a verdict:

1. Raw unadjusted spreads.
2. AVGO alone as custom silicon (H1 only).
3. Unweighted regression.
4. Calendar-year fixed effects.
5. `RAISE` reshuffled within calendar year, 9,999 permutations.
6. Dates with any Type F row removed (18 raise and 13 no-change remain).
7. All G5 clash dates removed. This leaves 8 raise and 6 no-change dates, so **no p-value will be given** and the events are listed.
8. Student-t errors against Gaussian (tail-audit), with the most down-weighted dates listed.
9. Word-only (Type Q) codes set to 0 (23 raise and 18 no-change dates).

Checks 4 and 5 matter most, because of the G7 time mix.

**Descriptive only, no p-values:** a T+1 to T+5 path chart; SK Hynix and Samsung next Seoul-session moves relative to KOSPI (prices pulled in Stage 2); every cut date; estimates before and from 1 Jan 2025.

If a group falls below 8 dates on either side, the events are printed and no p-value is given. Every test run, including failed or abandoned ones, goes in `outputs/tests_run.csv`. Anything not listed here is labelled POST-HOC, goes in its own section and cannot change a verdict.

## 8. Events and `RAISE` vector

26 raise, 15 no-change, 4 cut. "Clash" uses the G5 kinds a, b and c. "Weight" is the inverse of the `CUS_MEM` residual variance in the estimation window.

| T | Season | Reporters | Signal | `RAISE` | Clash | Type F row | Weight |
|---|---|---|---|---|---|---|---|
| 2023-01-24 | 2023Q1 | MSFT | 0 | 0 | - | - | 0.259 |
| 2023-02-01 | 2023Q1 | META | -1 | left out (cut) | - | - | 0.254 |
| 2023-02-02 | 2023Q1 | AMZN, GOOGL | 0 | 0 | - | - | 0.254 |
| 2023-04-25 | 2023Q2 | GOOGL, MSFT | +1 | 1 | a | - | 0.230 |
| 2023-04-26 | 2023Q2 | META | 0 | 0 | a | - | 0.225 |
| 2023-04-27 | 2023Q2 | AMZN | 0 | 0 | b | - | 0.224 |
| 2023-07-25 | 2023Q3 | GOOGL, MSFT | 0 | 0 | a c | - | 0.185 |
| 2023-07-26 | 2023Q3 | META | -1 | left out (cut) | a | - | 0.185 |
| 2023-08-03 | 2023Q3 | AMZN | -1 | left out (cut) | - | yes | 0.185 |
| 2023-10-24 | 2023Q4 | GOOGL, MSFT | 0 | 0 | - | - | 0.184 |
| 2023-10-25 | 2023Q4 | META | 0 | 0 | a | yes | 0.184 |
| 2023-10-26 | 2023Q4 | AMZN | 0 | 0 | b | - | 0.184 |
| 2024-01-30 | 2024Q1 | GOOGL, MSFT | +1 | 1 | a b c | - | 0.382 |
| 2024-02-01 | 2024Q1 | AMZN, META | +1 | 1 | - | - | 0.380 |
| 2024-04-24 | 2024Q2 | META | +1 | 1 | a | - | 0.225 |
| 2024-04-25 | 2024Q2 | GOOGL, MSFT | +1 | 1 | a b | yes | 0.224 |
| 2024-04-30 | 2024Q2 | AMZN | +1 | 1 | b c | - | 0.222 |
| 2024-07-23 | 2024Q3 | GOOGL | 0 | 0 | - | - | 0.168 |
| 2024-07-30 | 2024Q3 | MSFT | 0 | 0 | a b c | - | 0.161 |
| 2024-07-31 | 2024Q3 | META | +1 | 1 | a | - | 0.161 |
| 2024-08-01 | 2024Q3 | AMZN | 0 | 0 | b | - | 0.161 |
| 2024-10-29 | 2024Q4 | GOOGL | +1 | 1 | b | - | 0.146 |
| 2024-10-30 | 2024Q4 | META, MSFT | +1 | 1 | a | - | 0.146 |
| 2024-10-31 | 2024Q4 | AMZN | +1 | 1 | b | yes | 0.147 |
| 2025-01-29 | 2025Q1 | META, MSFT | +1 | 1 | a | yes | 0.083 |
| 2025-02-04 | 2025Q1 | GOOGL | +1 | 1 | b | yes | 0.081 |
| 2025-02-06 | 2025Q1 | AMZN | 0 | 0 | - | yes | 0.081 |
| 2025-04-24 | 2025Q2 | GOOGL | 0 | 0 | b | - | 0.071 |
| 2025-04-30 | 2025Q2 | META, MSFT | +1 | 1 | - | - | 0.077 |
| 2025-05-01 | 2025Q2 | AMZN | 0 | 0 | - | - | 0.077 |
| 2025-07-23 | 2025Q3 | GOOGL | +1 | 1 | a | - | 0.091 |
| 2025-07-30 | 2025Q3 | META, MSFT | +1 | 1 | a | - | 0.121 |
| 2025-07-31 | 2025Q3 | AMZN | +1 | 1 | - | - | 0.121 |
| 2025-10-29 | 2025Q4 | GOOGL, META, MSFT | +1 | 1 | a | - | 0.131 |
| 2025-10-30 | 2025Q4 | AMZN | +1 | 1 | a | - | 0.131 |
| 2026-01-28 | 2026Q1 | META, MSFT | +1 | 1 | a | yes | 0.093 |
| 2026-02-04 | 2026Q1 | GOOGL | +1 | 1 | - | yes | 0.091 |
| 2026-02-05 | 2026Q1 | AMZN | +1 | 1 | - | yes | 0.091 |
| 2026-04-29 | 2026Q2 | AMZN, GOOGL, META, MSFT | +1 | 1 | a | yes | 0.068 |
| 2026-07-22 | 2026Q3 | GOOGL | +1 | 1 | - | - | 0.045 |
| 2026-07-29 | 2026Q3 | META, MSFT | +1 | 1 | a | - | 0.045 |
| 2026-07-30 | 2026Q3 | AMZN | +1 | 1 | - | - | 0.045 |
| 2026-10-21 | 2026Q4 | META | +1 | 1 | - | - | 0.057 |
| 2026-10-28 | 2026Q4 | GOOGL, MSFT | -1 | left out (cut) | a | - | 0.059 |
| 2026-10-29 | 2026Q4 | AMZN | 0 | 0 | a b | - | 0.059 |

## 9. Stage 2

- Starts only after this design is merged and Nigel says so, on a new branch from `main`.
- `python -m src.analysis --stage2` runs once, as locked, and its raw outputs are committed before any prose. It was tested end to end in Stage 1 on simulated prices only.
- The chart script, the Seoul-session table and the script that checks every number in the text against an output file are written in Stage 2. They cannot change an estimate, a p-value or a verdict.
- **Wording.** A result that is not significant is "not resolved at N = <n>; effects smaller than about 3.3 points could be missed". Never "no difference", "equal", "not unusual", "as expected" or "priced in" as a conclusion. Never "capex causes" or "proves".
- **Follow-up.** The Q4 2026 reports (expected late January to early February 2027) are `prior-only` and cannot confirm or overturn v1 alone. Adding them to the sample is a new version.

**Authorship.** All scripts and both coding passes were written by Claude Code. Nigel wrote the study brief and ran `src/timing.py` against SEC. Source files and hashes: `data/raw_manifest.csv`.

Nothing here is a trading recommendation.

## Revision 1, 22 Dec 2026

**Why.** Cora reviewed the design in PR #50 and asked for changes. Cora raised every point below. **No result existed at the time:** no return from T to T+5 of any sample event had been computed, and `--stage2` had not been used. Nothing above this heading was edited. Where this revision differs from the text above, this revision applies.

**Consequence: the mode changes from `CONFIRMATORY` to `DESCRIPTIVE`.** Every hypothesis will be reported as DESCRIPTIVE ONLY (`prior-only`), whatever Stage 2 shows.

### 1. Stability check 4 (H1, H2 and H3)

Add to the three checks in section 6: **the calendar-year fixed effects estimate keeps the sign of `b`, and its restricted-bootstrap raw p is 0.10 or less.** Same weights, season clusters, draws and seed as the main test, with a dummy for each calendar year in place of the intercept. All four checks are needed. A failure means FRAGILE under the existing verdict table, whose p conditions are unchanged. Robustness check 4 reports the same regression in full.

### 2. Detectable effect and mode

The detectable effect is now **the smallest average effect at which H1 comes out SUPPORTED under the full rule (raw p, Romano-Wolf p and all four stability checks) in 80% of simulations**, interpolated between whole points as before. If it is above 4.0 points the mode is `DESCRIPTIVE`. The 4.0 limit, the 80% level and every p threshold are unchanged. The verdict rule is run as if the mode were `CONFIRMATORY`.

| Definition | Detectable effect |
|---|---|
| Old: raw p <= 0.05 only | 3.3 points |
| **New: full rule** | **4.5 points** |

At a true effect of 4 points H1 comes out SUPPORTED in 73.3% of 2,000 simulations; at 5 points, 86.1%. **4.5 is above 4.0, so the mode is `DESCRIPTIVE`.**

- `config/mode.yaml` is changed to match. In this mode the only verdict that can be given is DESCRIPTIVE ONLY. Estimates, intervals, p-values and all four checks are still reported, but no hypothesis can be called supported or killed.
- In section 9, "effects smaller than about 3.3 points could be missed" becomes "about 4.5 points".
- The G6 row in section 4 ("PASS", 3.3 points) is replaced by this section.

### 3. Pure year-gap test

`docs/capex_verdict_reachability.md` is rerun with four checks and 2,000 simulations per row (400 before), and gains a test with **zero effect inside every calendar year**. All 2024 to 2026 dates, raise and no-change alike, are shifted against 2023 by a constant (4.82 points up or down) sized so that the pooled `b` is +3 or -3. Any SUPPORTED or OPPOSITE SIGN verdict is then false.

| Pooled `b` | Verdict | Three checks | Four checks |
|---|---|---|---|
| +3 | SUPPORTED | **41.6%** | **4.5%** |
| -3 | OPPOSITE SIGN | **41.3%** | **4.8%** |

The rule set in advance was to stop if four checks gave more than 10%. They do not. With three checks, the first version of this design would have called a pure year gap a real effect about four times in ten.

These figures use the `CONFIRMATORY` verdict rule. Under it all five verdicts are still reached. They replace the FRAGILE shares quoted in section 6: with four checks an even 3-point effect is FRAGILE in 22.3% of runs, and one that sits only on memory-clash dates in 38.4%.

### 4. Robustness check 8

Renamed **"Student-t refit"**. It reports the estimate and a normal-approximation 95% interval, and lists the most down-weighted dates. It has **no p-value**.

### 5. When rule C9 was added

Section 2 says rule C9 was added "after coding pass 1 was complete". That wording is wrong. The codebook wording, "after both passes", is right. On 22 Dec 2026 (UTC, from the coding session's log):

- **12:43:** both coders had finished their original passes (85 rows each).
- **12:45:** agreement was computed (85 of 85 codes) and the coded rows were read. Rule C9 was then written, after reading Microsoft's calendar-2026 statements, including the October 2026 cut.
- **12:45 to 12:46:** each coder was asked separately to apply C9 and wrote its own file (`pass_A_c9.csv`, `pass_B_c9.csv`, three rows each). Raise, no-change and cut dates were first counted after that.

So the 88-of-88 agreement is 85 rows coded before C9 plus 3 coded under it. **The author of the rule knew what the affected statements said**, though not any stock return. Git cannot show this order, because the codebook and all pass files entered the repository together in commit `3fb04e4`; the session log is not in the repository.

### 6. Further disclosures

- **Few shuffles in two years.** Robustness check 5 reshuffles `RAISE` within calendar year. 2023 (1 raise, 8 no-change) and 2026 (8 raise, 1 no-change) allow only **9 arrangements each**; 2024 allows 220 and 2025 allows 165. Check 5, and the year fixed effects in check 4, therefore rest mostly on 2024 and 2025.
- **H3 power is not estimated.** The simulated effect sits in custom silicon, so it enters `CUS_MEM` and `CUS_GPU` but not `GPU_MEM`. The power file gives only the false-positive rate for H3.
- **Who wrote the brief.** The study brief was drafted by Nigel's Claude research desk, not by Nigel. Section 9 says "Nigel wrote the study brief"; that is wrong.
