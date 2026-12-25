Version: v2, 2026-12-25

# Study 4: results

**v2 changes three labels, not a number or a rule.** H1, H4a and H5a go from killed to **inconclusive**, because the two standard models disagree and the term premium cannot be observed directly. None of the three ideas is revived. See [Could the tests have found it?](#could-the-tests-have-found-it-v2-25-dec-2026), [`REVISIONS.md`](REVISIONS.md) and the frozen [v1](versions/v1/RESULTS.md).

Pre-registration frozen in `596af1d`; definitional deviations D1-D2 committed in `649d424` before any result; analysis code committed in `726d13b` before its first run. Numbers below are copied from `out/*.csv` and `out/tests_run.csv`. No narrative.

Changes in basis points (bp). 2026 windows end 2026-11-13 unless stated. BH at q = 0.10 over {H3, H4a, H4b, H5a}.

## Hypotheses

| ID | Verdict | Key number | n | Raw p | BH p |
|---|---|---|---|---|---|
| **H1** | Rule: "path driven". **Reading (v2): INCONCLUSIVE** (v1: killed) | ACM: Δy10 +86.6, ΔRNY10 +89.0, ΔTP10 -2.4, share **-0.03**. KW: Δy10 +89.3, ΔRNY10 +47.8, ΔTP10 +41.5, share **0.47**. Both below 0.5. | 2 models | n/a | n/a |
| **H2** | **Prior only (N = 6 < 8)** | 2026 window TP share: ACM **0.10**, KW **0.46**. Lower than every reported prior-window share under both models (4 of 6 prior windows reported; 1997 and 2004 have abs(Δy10) < 25bp) | 6 prior + 2026 | n/a | n/a |
| **H3** | **Killed** | R² 2026 = **0.668** (β 0.73); 21 of 36 base years have R² ≤ 2026; 10th percentile of 1990-2025 = 0.429 | 218 days | 0.595 | **0.791** |
| **H4a** | Rule: killed (t < 2; fails BH). **Reading (v2): INCONCLUSIVE** | β = 16.4 bp ACM TP10 per unit Δln WTI, **t 1.47** | 46 weeks | 0.071 | **0.285** |
| **H4b** | **Killed** (t < 2; fails BH) | 2026 × Δln WTI interaction = -12.3, **t -0.81** (base slope 28.7) | 1,917 weeks (46 in 2026) | 0.791 | **0.791** |
| **H5a** | Rule: killed (fails BH). **Reading (v2): INCONCLUSIVE** | β = **0.042** bp ACM TP10 per bp ΔDGS2, sign positive, t 0.48, R² 0.002 | 255 days | 0.633 | **0.791** |
| **H5b** | **Prior only (N = 7 < 8)** | 2026 mean D1 share **0.487** vs 1994-2025 mean **0.525**; 3 of 7 days above the benchmark | 7 days (benchmark 255) | n/a | n/a |

**Survivors of BH: none.** All four tested claims fail the pre-registered rule. Two of them (H3, H4b) stay killed; H4a and H5a are now read as inconclusive (v2). Kill log: `out/killed_hypotheses.md`.

### H2 table (PRIOR ONLY, N = 6 < 8)

Window t0-126 to t0+41 trading days, on each model's own calendar. Share is ΔTP10 / Δy10, not reported if abs(Δy10) < 25bp (D2).

| Episode (t0) | Model | Start | End | y10 start (%) | TP10 start (%) | Δy10 | ΔRNY10 | ΔTP10 | Share |
|---|---|---|---|---|---|---|---|---|---|
| 1994-02-04 | ACM | 1993-07-30 | 1994-04-06 | 6.07 | 2.45 | +105.8 | +78.3 | +27.5 | 0.26 |
| 1997-03-25 | ACM | 1996-09-18 | 1997-05-22 | 6.87 | 1.85 | -9.9 | +5.8 | -15.7 | n/r |
| 1999-06-30 | ACM | 1998-12-28 | 1999-08-31 | 5.07 | 0.78 | +125.0 | +41.6 | +83.3 | 0.67 |
| 2004-06-30 | ACM | 2003-12-29 | 2004-08-27 | 4.52 | 2.32 | -3.2 | +43.3 | -46.4 | n/r |
| 2015-12-16 | ACM | 2015-06-16 | 2016-02-17 | 2.43 | 0.38 | -52.9 | +1.4 | -54.3 | 1.03 |
| 2022-03-16 | ACM | 2021-09-13 | 2022-05-13 | 1.37 | -0.51 | +164.5 | +134.8 | +29.7 | 0.18 |
| **2026-09-16** | **ACM** | 2026-03-18 | 2026-11-13 (t0+40) | 4.31 | 0.65 | **+80.5** | **+72.7** | **+7.8** | **0.10** |
| 1994-02-04 | KW | 1993-07-30 | 1994-04-06 | 6.09 | 1.64 | +106.1 | +56.5 | +49.6 | 0.47 |
| 1997-03-25 | KW | 1996-09-18 | 1997-05-22 | 6.87 | 1.72 | -10.9 | -7.2 | -3.6 | n/r |
| 1999-06-30 | KW | 1998-12-28 | 1999-08-31 | 5.10 | 0.88 | +117.8 | +61.5 | +56.3 | 0.48 |
| 2004-06-30 | KW | 2003-12-29 | 2004-08-27 | 4.52 | 1.18 | -3.8 | +8.2 | -12.0 | n/r |
| 2015-12-16 | KW | 2015-06-16 | 2016-02-17 | 2.53 | 0.35 | -61.3 | -24.4 | -36.8 | 0.60 |
| 2022-03-16 | KW | 2021-09-13 | 2022-05-13 | 1.45 | -0.22 | +153.3 | +78.6 | +74.7 | 0.49 |
| **2026-09-16** | **KW** | 2026-03-18 | 2026-11-13 (t0+40) | 4.32 | 0.61 | **+81.8** | **+44.5** | **+37.3** | **0.46** |

### H5b days (PRIOR ONLY, N = 7 < 8)

D1 share = abs(ΔTP10) / (abs(ΔTP10) + abs(ΔRNY10)), ACM. Benchmark: 1994-2025 mean = 0.525 (n = 255).

| Date | ΔDGS2 | ΔDGS10 | ΔACMY10 | ΔACMRNY10 | ΔACMTP10 | D1 share |
|---|---|---|---|---|---|---|
| 2026-01-28 | +3 | +2 | +2.6 | +0.3 | +2.3 | 0.88 |
| 2026-03-18 | +8 | +6 | +6.4 | +6.0 | +0.4 | 0.06 |
| 2026-04-29 | +8 | +6 | +6.5 | +5.0 | +1.5 | 0.23 |
| 2026-06-17 | +15 | +6 | +6.8 | +11.4 | -4.6 | 0.29 |
| 2026-07-29 | -4 | +6 | +7.0 | -5.4 | +12.4 | 0.70 |
| 2026-09-16 | +7 | +1 | +1.0 | +5.0 | -3.9 | 0.44 |
| 2026-10-28 | -3 | +6 | +6.5 | -2.0 | +8.5 | 0.81 |

## Robustness checks (reported, not in the FDR family)

1. **R1, Kim-Wright in place of ACM.** **H4a flips:** β 21.7, **t 3.22**, one-sided p 0.0006. **H4b does not flip:** interaction +10.4 (sign reverses from ACM's -12.3), t 1.29, p 0.098. **H5a flips:** β **0.325**, **t 12.9**, p 2.7e-38, R² 0.60. Under the CLAUDE.md rule, H4a and H5a hold under KW only and are **model-dependent**.
2. **R2, ΔDGS30 in place of ΔDGS10 (H3).** R² 2026 = 0.392; 16 of 36 base years ≤ 2026; p 0.459. **No flip.**
3. **R3, excluding 2020-03-01 to 2020-04-30 (H4).** H4a is unchanged (2026-only sample): t 1.47, p 0.071. H4b: interaction -20.3, t -1.38, p 0.916. **No flip.**
4. **R4, H1 with end date 2026-11-17 (ACM).** Δy10 +82.5, ΔTP10 -0.1, share -0.001. **No flip** (still below 0.5).
5. **R5, real vs breakeven split of ΔDGS10 over the H1 window.** ΔDGS10 **+97** = ΔDFII10 **+98** + ΔT10YIE **-1**; residual **0.0** (see data notes: in this data T10YIE equals DGS10 - DFII10 on every date).

## Could the tests have found it? (v2, 25 Dec 2026)

Descriptive, run after the results were known, by `src/kill_power_check.py` (output: `out/kill_power_check.json`). It re-runs no pre-registered test. **For H4a and H5a the smallest effects that matter were chosen after the results were known.** H1 uses the study's own bar.

**H1, share of the rise in the 10-year.** The bar is half the rise.

| Model | Rise | Term premium | Share | Short of half by |
|---|---|---|---|---|
| ACM (main) | +86.6bp | -2.4bp | **-3%** | 45.7bp |
| Kim-Wright (second) | +89.3bp | +41.5bp | **46.5%** | **3.1bp** |

- Both models put the term premium under half, on all 462 nearby pairs of start and end dates. The second model never goes above 49.0%.
- But they differ by **44bp**, about 14 times the 3.1bp margin, and neither comes with an error band. "Probably no more than half" is what is shown. "Mostly the Fed path" holds only under the main model.

**H4a and H5a.**

| Test | Model | Slope | 90% range | Smallest effect that matters | Chance of finding it |
|---|---|---|---|---|---|
| Oil, H4a | ACM (main) | 16.4 | **-2.0 to +34.9** | 20bp per unit of log oil (about 2bp for a 10% oil move) | **56%** |
| Oil, H4a | Kim-Wright (second) | 21.7 | **10.6 to 32.8** | same | 91% |
| Fed days, H5a | ACM (main) | 0.04 | **-0.10 to +0.19** | 0.20, a fifth of the 2-year's move | **73%** |
| Fed days, H5a | Kim-Wright (second) | 0.33 | **0.28 to 0.37** | same | above 99% |

- **Oil.** The main model cannot rule out a 20bp slope. The second model finds one clearly above zero.
- **Fed days.** The main model alone would rule out 0.20, just. The second model says clearly yes.
- **Against reviving either idea.** Kim-Wright's daily term premium is close to half of whatever the yield does (NOTE.md, X1), so its positive slopes are partly built in. That is a reason for doubt, not proof that the main model is right.
- **Not re-checked:** H4b (killed, no entry of its own in `FINDINGS.md`). H3 stays killed.

Kill basis: ud-fed-path-vs-term-premium-h1-path-driven | smallest effect that matters half the rise (the study's own bar) | 90% range n/a, no error band: -3% main model, 46.5% second model | chance of finding it cannot be judged
Kill basis: ud-fed-path-vs-term-premium-h4-oil | smallest effect that matters 20bp per unit of log oil | 90% range -2.0 to +34.9 main model, 10.6 to 32.8 second model | chance of finding it 56% main model
Kill basis: ud-fed-path-vs-term-premium-h5-fed-days | smallest effect that matters 0.20 | 90% range -0.10 to +0.19 main model, 0.28 to 0.37 second model | chance of finding it 73% main model
Kill basis: ud-fed-path-vs-term-premium-h3-no-decoupling | smallest effect that matters R-squared at or below 0.43 (the study's own bar) | 90% range 0.61 to 0.71 | chance of finding it not computed, the range decides

## Model disagreement (ACM vs Kim-Wright)

- **H1 window:** ΔTP10 differs by **44bp** (ACM -2.4, KW +41.5) and ΔRNY10 by **41bp** (ACM +89.0, KW +47.8), for nearly the same Δy10 (+86.6 vs +89.3). Both shares fall below 0.5, but ACM by 0.53 and KW by 0.03.
- **Level gap, ACM TP10 minus KW TP10:** +17.7bp on 2025-12-31, **-26.2bp** on 2026-11-13. Over 1990-2026: mean +24bp, mean absolute 57bp, range -128bp (2022-04-01) to +236bp (2008-11-03). (E9)
- **Daily ΔTP10 correlation:** 0.63 over 1990-2026, 0.61 in 2026. In 2026 the daily standard deviation is 3.85bp for ACM and 1.94bp for KW.
- **FOMC days:** H5a slope 0.04 (ACM) vs 0.33 (KW).
- **Oil:** 2026 weekly oil slope t 1.47 (ACM) vs 3.22 (KW).
- **Current level percentiles (1990-2026 daily):** ACM TP10 0.75% on 2026-11-17, **44th** percentile; KW TP10 0.99% on 2026-11-13, **62nd** percentile. (E10)

## Data notes and logged issues

- **No WTI weeks dropped.** The only negative WTI print (-36.98 on Monday 2020-04-20) is not a week-end value. The week ending 2020-04-24 uses 15.99, so no weekly value is ≤ 0.
- **2026 hike window truncated** to t0+40 (2026-11-13) under both models. Its 41st trading day after 2026-09-16 falls after the common end date.
- **T10YIE = DGS10 - DFII10 exactly** in this data (max absolute residual 9e-16 over 5,973 dates). The R5 residual is therefore zero by construction.
- **DGS30, 2002-02-19 to 2006-02-08:** the file has values throughout, with level jumps at both ends (+17bp on 2002-02-19, -16bp on 2006-02-09). This is believed (not verified) to be the period when Treasury did not issue the 30-year, with FRED carrying an estimated series. It affects R2 only, and no year fell below the 100-day minimum used in R2.
- **H3 decision rule:** the rank rule (p ≤ 0.10) and the PREREG's wording ("below the 10th percentile of 1990-2025") agree for both H3 and R2. The edge case where they could differ (3 base years at or below 2026) did not arise.
- **No announcement days lost:** all 255 scheduled announcement days from 1994-02-04 to 2025-12-31, and all 7 in 2026, have every series on t and on its previous published date.
- `src/live_p1.py` is written but not run. It needs a data refresh that includes 2026-12-09.

## Exhibits (`out/exhibits/`, PNG plus CSV)

E1 decomposition 1990-2026; E2 H1 attribution; E3 hike-window paths; E4 yearly R²; E5 rolling oil β; E6 FOMC-day scatter; E7 real vs breakeven 2026; E8 2026 timeline; E9 ACM minus KW TP10; E10 current TP percentile.

## Addendum, 20 Nov 2026: term-premium level percentiles (descriptive)

Descriptive only. This is not a test and nothing above changes. The original E10 line in "Model disagreement" ranked ACM on 2026-11-17 (44th, 1990-2026) and is kept as written. E10 has been redrawn to show the windows below, all measured on the common date **2026-11-13** within windows that end on that date. Percentile is the share of days in the window at or below the value. Source: `out/exhibits/E10_tp_percentile.csv`.

| Model | Date | TP10 (%) | 1990-2026 | 2009-2026 | 2015-2026 |
|---|---|---|---|---|---|
| ACM | 2026-11-13 | 0.72 | **43rd** | **73rd** | **96th** |
| Kim-Wright | 2026-11-13 | 0.99 | **62nd** | **96th** | **99th** |
| ACM | 2025-12-31 | 0.75 | 44th | 74th | 97th |
| Kim-Wright | 2025-12-31 | 0.57 | 41st | 82nd | 90th |

The level is high for the post-2008 era. The full-sample percentile understates it because term premia have trended down since 1990. The ACM level was already at the 97th percentile since 2015 on 31 Dec 2025 and barely changed in 2026, consistent with H1 (ACM ΔTP10 -2.4bp).

## Live check P1 (9 Dec 2026)

Recorded 14 Dec 2026 with `python -m src.live_p1` (output in `out/live_p1.json`; a row is logged in `out/runs.csv`). PREREG P1: one observation, no inference. It is not a test and is not in the BH family.

**Data:** a refresh in `data/raw/refresh_2026-12-14/`; the frozen files are not edited.
- **ACM:** NY Fed `ACMTermPremium.xls`, pulled 14 Dec 2026, last date 2026-12-10. Against the frozen file over the 9,206 overlapping days, the largest revision is 0.70bp (TP10), 0.73bp (RNY10) and 0.03bp (Y10), all on 2022-04-01.
- **FRED:** read through the FRED API (Firecrawl's FRED provider), because fredgraph.csv kept resetting the connection from this session. Vintages are 12-14 Dec 2026.
- **Kim-Wright:** THREEFYTP10 was last published for 2026-12-04, so **KW is not available for 9 Dec**.

| Series | 8 Dec | 9 Dec | Change (bp) |
|---|---|---|---|
| DGS2 | 4.83 | 4.78 | **-5** |
| DGS10 | 5.01 | 4.92 | **-9** |
| DFII10 (real) | 2.88 | 2.81 | **-7** |
| T10YIE (breakeven) | 2.13 | 2.11 | **-2** |
| ACMY10 (zero) | 4.977 | 4.954 | **-2.32** |
| ACMRNY10 (expected path) | 4.362 | 4.359 | **-0.31** |
| ACMTP10 | 0.615 | 0.595 | **-2.01** |

- **ACM identity:** ΔY10 = ΔRNY10 + ΔTP10, with a residual of 0.00bp.
- **Model-free identity:** ΔDGS10 = ΔDFII10 + ΔT10YIE, -9 = -7 + -2, with a residual of 0.
- **D1 share (PREREG deviation D1, ACM):** |ΔTP10| / (|ΔTP10| + |ΔRNY10|) = **0.87**. The 1994-2025 FOMC-day mean is 0.525.
- **Trigger 4 (NOTE): FIRED.** The D1 share is above 0.5, and ΔTP10 is negative, the same sign as both ΔDGS10 and ΔACMY10.
- **Alternative ratios, for comparison only (not the pre-registered definition):**
  - |ΔTP10| / |ΔDGS10| = **0.22**. On this definition, trigger 4 would not fire.
  - |ΔTP10| / |ΔACMY10| = 0.87.
- **Par versus zero gap:** ΔDGS10 - ΔACMY10 = **-6.7bp**. Since 1990, 0.49% of days had a gap at least this large (median 0.62bp, 99th percentile 5.15bp). In the frozen data to 17 Nov, 2026 had two such days, with a maximum of 7.8bp. The cause was not investigated.
- **Size of the term-premium move:** the 2026 daily SD of ΔACMTP10 is 3.84bp, and 57.3% of 2026 days had a larger absolute move than 2.01bp.
- **H5a comparison:** the fitted ΔACMTP10 = -0.201 + 0.042 x (-5) = **-0.41bp**, against an actual -2.01bp, a residual of -1.60bp. The H5a slope was killed (BH 0.791), so the fitted line is a reference, not a forecast.

**No verdict changes.**
