# PREREG: In AI-led Nasdaq selloffs, do funds lead and retail absorb, or does retail fear lead and funds amplify?

Dated **30 Nov 2026**. Committed before any flow, sentiment or positioning statistic is computed. Governing rules: repo-root `RESEARCH_PROTOCOL.md`. Nothing here is a trading recommendation.

## What was seen before writing this

- **The data pack has not been seen.** `positioning_retail_sentiment_pack.zip` (30 Nov 2026 pull) and its README were not attached to the session that wrote this file. No ProShares, Direxion, CFTC, AAII or quoted-figure series has been opened.
- **Yahoo daily OHLCV for ^NDX, QQQ, SMH and SOXX**, 2017-06-01 to 2026-11-27 (`data/raw/MANIFEST.csv`). The only computation on them is the episode list below: NDX closes, rolling 120-session highs, and the drawdown crossings. No volume, flow or return statistic has been computed.
- **The Oct-Nov 2026 episode was already examined in chat on 30 Nov 2026.** That chat found that leveraged long ETF shares rose and that hedge funds net sold first. **That episode is therefore DESCRIPTIVE only.** It falls after the confirmatory window (which ends 2026-09-30) and enters no test below.
- **Network limits at registration.** Only Yahoo is reachable from this environment. `publicreporting.cftc.gov`, proshares.com and aaii.com are blocked. CFTC TFF data for 2018-2021 (needed to extend the pack, which starts 2022) is therefore not yet obtained; see "Missing data rule".

## Candidates (written before results)

- **A (Nigel's original theory):** retail fear leads; funds amplify, then cover into retail selling.
- **B:** funds de-risk first; retail buys the dip.
- **D:** mechanical flows (leveraged-ETF daily rebalancing, options) amplify moves regardless of anyone's view.

(The labels follow the study brief; there is no candidate C.)

## Episodes (data-defined, fixed now)

**Rule.** Every Nasdaq-100 drawdown of 10% or more from its 120-trading-day high, 2018-01-01 to 2026-09-30, merged if less than 40 trading days apart. Window = high date to trough date. Operationally (`src/episodes.py`, NDX closes):
1. dd(t) = close(t) / max(close over the 120 sessions ending t) - 1.
2. A run is a maximal block of consecutive sessions with dd <= -10% whose first day falls in [2018-01-01, 2026-09-30].
3. Run high = the date of the 120-session max close as of the run's first day. Run trough = the date of the minimum close from that high to the run's last day, capped at 2026-09-30.
4. If the next run starts fewer than 40 sessions after the previous run's last day, they merge into one episode: the earlier high, and the minimum close over the merged span.
5. Window = high date to trough date, inclusive.

Closes are used, not intraday highs and lows. "Rises" below means strictly greater than 0.

**The 12 episodes (fixed; listed before any flow was computed):**

| # | High date | High | -10% crossed | Trough date | Trough | Depth | Sessions high to trough | Runs merged |
|---|---|---|---|---|---|---|---|---|
| 1 | 2018-01-26 | 7,022.97 | 2018-02-08 | 2018-02-08 | 6,306.10 | -10.2% | 9 | 2 |
| 2 | 2018-08-29 | 7,660.18 | 2018-10-24 | 2018-12-24 | 5,899.35 | -23.0% | 80 | 6 |
| 3 | 2019-05-03 | 7,845.73 | 2019-06-03 | 2019-06-03 | 6,978.02 | -11.1% | 20 | 1 |
| 4 | 2020-02-19 | 9,718.73 | 2020-02-27 | 2020-03-20 | 6,994.29 | -28.0% | 22 | 6 |
| 5 | 2020-09-02 | 12,420.54 | 2020-09-08 | 2020-09-23 | 10,833.33 | -12.8% | 14 | 6 |
| 6 | 2021-02-12 | 13,807.70 | 2021-03-08 | 2021-03-08 | 12,299.08 | -10.9% | 15 | 1 |
| 7 | 2021-11-19 | 16,573.34 | 2022-01-20 | 2022-12-28 | 10,679.34 | -35.6% | 277 | 5 |
| 8 | 2023-07-18 | 15,841.35 | 2023-10-26 | 2023-10-26 | 14,109.57 | -10.9% | 71 | 1 |
| 9 | 2024-07-10 | 20,675.38 | 2024-08-02 | 2024-08-07 | 17,867.37 | -13.6% | 20 | 2 |
| 10 | 2025-02-19 | 22,175.60 | 2025-03-10 | 2025-04-08 | 17,090.40 | -22.9% | 34 | 3 |
| 11 | 2025-10-29 | 26,119.85 | 2026-03-27 | 2026-03-30 | 22,953.38 | -12.1% | 103 | 1 |
| 12 | 2026-06-02 | 30,660.60 | 2026-07-29 | 2026-07-29 | 27,192.31 | -11.3% | 39 | 1 |

Machine-readable: `outputs/episodes.csv`. Episode 7 is the whole 2022 bear (the 40-session merge rule joins its legs). Not every episode is "AI-led"; the rule is data-defined and no episode is dropped on judgment.

**Descriptive only:** the Oct-Nov 2026 selloff (after the window).

## Measures per episode (high date to trough date)

- **R1, retail long proxy:** % change in shares outstanding of leveraged LONG Nasdaq/S&P ETFs (TQQQ, QLD, UPRO, SSO), ProShares official file.
  - **Primary:** the equal-weighted mean of the four funds' % changes, using shares on the last date on or before the high date and on or before the trough date.
  - **Robustness:** AUM-weighted, with weights = AUM on the high date.
- **R2, retail inverse proxy:** the same for leveraged INVERSE funds (SQQQ, QID, SPXU, SDS).
- **SOXL / SOXS** exist only from 2025 in the pack. They are used **only** in a robustness variant for episodes 10-12 (SOXL added to R1, SOXS to R2), never in the primary.
- **F1, fund proxy:** change in CFTC TFF leveraged-funds net position, long minus short, in contracts, for E-mini Nasdaq-100 (NQ) plus E-mini S&P 500 (ES), high to trough.
  - The change is standardised by the 3-year (156-week) trailing sd of the weekly net position level, measured as of the report date on or before the high date.
  - Report dates are mapped to the last report on or before each window date.
  - Micro contracts are excluded from the primary. Robustness: notional-weighted (contracts x multiplier x index level).
  - Contract names are spliced on `market_and_exchange_names`; the mapping table is recorded in an amendment before computation.
- **S1, sentiment:** AAII bull-minus-bear spread, residualised on that survey week's NDX return.
  - The NDX return runs from the close on the Wednesday before the survey week to the close on the survey Wednesday (or the prior session if that is a holiday).
  - The OLS fit uses **1987 to 2017 only**. Its coefficients are applied unchanged from 2018 on.

## Hypotheses and verdict rules

**H1 (retail absorbs; supports B).**
- **HOLDS:** R1 rises in at least 70% of episodes AND R2 falls in at least 60%.
- **KILLED:** R1 rises in fewer than 50% of episodes.
- **WEAK:** otherwise.
- **Also reported:** a Beta(1,1) prior gives a Beta(1 + k, 1 + n - k) posterior for the share of episodes with R1 > 0; its 90% equal-tailed interval is reported.
- **p-value for the multiple-testing step:** one-sided exact binomial P(X >= k | n, 0.5) for R1 > 0.

**H2 (funds lead sentiment; supports B over A).**
- **Statistic:** weekly cross-correlation of the change in F1 with the change in S1, at lags -6 to +6 weeks, over 2018-01 to 2026-09.
- **Lag convention:** corr(dF1(w), dS1(w + k)). k > 0 means funds move first; k < 0 means sentiment moves first; k = 0 is the same week.
  - CFTC positions are as of Tuesday, and the AAII survey closes Wednesday. Both are assigned to the week ending that Friday, so k = 0 contains a one-day F-first ordering. **k = 0 counts as neither** "funds first" nor "sentiment first".
- **Peak lag** = the lag with the largest |correlation|.
- **t-statistic** at each lag = Newey-West HAC t (Bartlett kernel, 6 lags) from regressing the standardised dS1(w + k) on the standardised dF1(w).
- **HOLDS:** the peak is at k > 0 with NW |t| > 2.
- **KILLED:** the peak is at k < 0 with |t| > 2.
- **INCONCLUSIVE:** otherwise, including a peak at k = 0.
- **All 13 lags count as trials** in `outputs/trials.csv`.

**H3 (mechanical amplifier, D; descriptive, no p-values).**
- **Flow:** daily leveraged-ETF rebalancing flow = sum over funds of AUM(t-1) x (L^2 - L) x r(t), where L is the fund's leverage (3, 2, -1, -2, -3) and r(t) is the underlying index return (close to close).
  - AUM(t-1) = shares outstanding(t-1) x NAV(t-1), from the issuer files in the pack.
  - -1x funds (e.g. PSQ, SH) are included when they are in the pack.
- **Nasdaq funds** (TQQQ, QLD, PSQ, QID, SQQQ): the flow is reported as % of QQQ dollar volume (close x volume, Yahoo).
- **Semis funds** (SOXL, SOXS; 2025 on): reported as % of SMH + SOXX dollar volume. **Labelled a proxy**, since the funds track a different index.
- **S&P funds:** reported in dollars only.
- **Scenario:** the forced flow from a -5% underlying day, using positions on 2026-10-06 vs 2026-11-27 (last date on or before each).

## Multiple testing

Benjamini-Hochberg at q = 0.10 across the H1 p-value and the 13 H2 lag p-values (14 tests).
- **H1:** a HOLDS verdict whose BH-adjusted p exceeds 0.10 is reported as "HOLDS by rule, not robust to BH" and scored **WEAK** in the verdict box.
- **H2:** the same applies at the peak lag.
- Killed hypotheses are reported as prominently as survivors.

## Small-N rules

- There are 12 episodes. Every per-episode value is printed in full.
- If a measure is unavailable for some episodes, n is reported, and any verdict on fewer than 8 episodes is "prior only".

## Missing data rule

- An episode missing a measure is dropped **for that measure only**. Nothing is imputed or substituted.
- If CFTC 2018-2021 cannot be obtained, F1 is missing for episodes 1-6, and H2 runs from the first CFTC week in the pack. The shortened window is reported as such.

## Data-mapping amendments

The pack has not been seen, so file names, column names, the CFTC contract-name splice table and the exact fund list are recorded later. They go in dated amendments below, **before any flow is computed**. Amendments may only map data to the definitions above. They may not change hypotheses, thresholds, lags or the episode list.

## Known limitations

- Leveraged-ETF holders are mostly but not only retail.
- CFTC "leveraged funds" include hedges and basis trades, so the study reads changes, not levels.
- Quoted prime-broker and JPM/Vanda figures use different methods and are 2026-only. They are timeline context and are never spliced into a series.
- There are few episodes, so the small-N rules apply.

## Scheduled re-read and kill conditions

- **Re-read:** mid-December 2026, when JPM's November Retail Radar and Robinhood's November metrics are out.
- **What would overturn B for 2026:**
  - evidence of net retail selling of AI exposure between 6 Oct and 5 Nov 2026, or
  - leveraged long ETF shares shrinking in the next selloff leg.

## Amendments

**A1 (30 Nov 2026, data mapping only; no flow computed).** Network access to
`publicreporting.cftc.gov` was granted after registration. CFTC TFF futures-only rows (dataset
gpe5-46if) were pulled from 2014-01-07 to 2026-11-17 (`data/raw/cftc_tff_futures_es_nq_2014_now.csv`;
splice table `data/raw/cftc_splice_table.csv`). Splice on `market_and_exchange_names`, with the
contract code constant:

| Leg | Code | Name to 2022-02-01 | Name from 2022-02-08 |
|---|---|---|---|
| ES (primary) | 13874A | E-MINI S&P 500 STOCK INDEX - CHICAGO MERCANTILE EXCHANGE | E-MINI S&P 500 - CHICAGO MERCANTILE EXCHANGE |
| NQ (primary) | 209742 | NASDAQ-100 STOCK INDEX (MINI) - CHICAGO MERCANTILE EXCHANGE | NASDAQ MINI - CHICAGO MERCANTILE EXCHANGE |
| Micro ES (robustness) | 13874U | MICRO E-MINI S&P 500 INDEX (from 2020-07-28) | same |
| Micro NQ (robustness) | 209747 | MICRO E-MINI NASDAQ-100 INDEX (from 2020-08-04) | same |

Each primary leg has 672 weekly reports, with no duplicates and no nulls in
`lev_money_positions_long` / `lev_money_positions_short`. Net = long - short. The missing-data
fallback for CFTC 2018-2021 is therefore not needed: F1 covers all 12 episodes, and H2 can run over
the full 2018-01 to 2026-09 window. The latest report is 2026-11-17 (as of the pull).

**A2 (30 Nov 2026, data mapping only; no flow, sentiment or positioning statistic computed).**
The pack `positioning_retail_sentiment_pack.zip` (30 Nov 2026 pull) was received and unzipped into
`data/raw/`. Only the CSVs are committed, keeping the pack's subfolders; its README is
`data/raw/README_datapack.md`. The two `.xls` / `.xlsx` files were not committed. What was seen before
writing A2: the README, headers, first rows, ticker lists and date ranges. No hypotheses,
thresholds, lags or episodes change.

| Measure | File (under `data/raw/`) | Columns / mapping |
|---|---|---|
| R1, R2 (primary) | `4_leveraged_etf_shares/proshares_geared_daily_shares_flows_2018_now.csv` (ProShares official, 2018-01-02 to 2026-11-27) | `shares_out` by `ticker`. R1 = TQQQ, QLD, UPRO, SSO; R2 = SQQQ, QID, SPXU, SDS. AUM weights (robustness) = `aum` on the high date. All 8 funds cover all 12 episodes. |
| R1/R2 SOX variant (episodes 10-12 only) | `4_leveraged_etf_shares/reconstructed_shares_outstanding_from_flows_2025_now.csv` | `SOXL_shares_out_reconstructed` added to R1, `SOXS_shares_out_reconstructed` to R2. These are rebuilt from etf.com flows, anchored on Direxion 27 Nov holdings; the pack reports a max 0.45% error on a TQQQ test. |
| F1 | `cftc_tff_futures_es_nq_2014_now.csv` (A1 pull) | net = `lev_money_positions_long` - `lev_money_positions_short`, codes 13874A + 209742. The pack's `1_hedge_fund_positioning/cftc_tff_equity_index_futures_weekly_2022_now.csv` is a cross-check only: identical on all 510 overlapping rows. |
| S1 | `5_aaii/aaii_sentiment_weekly_1987_now.csv` | `bull_bear_spread` (fractions). `date` is the report date (1,703 Thursdays, 321 Fridays, 27 Wednesdays). Survey Wednesday = last Wednesday on or before `date`. The last row (2026-11-26) was appended by the pack from the AAII results page. |
| NDX weekly return for S1 | `yahoo_ndx_daily_1985_now.csv` (new Yahoo pull, A2) | Close on the last session on or before the survey Wednesday, over the same 7 days earlier. Identical to `yahoo_ndx_daily.csv` on the overlap. |
| H2 weekly alignment | — | CFTC report date (Tuesday) and AAII survey Wednesday are each mapped to the Friday of their week. dF1 = weekly change in net (NQ + ES) / trailing 156-week sd of the net level. dS1 = weekly change in the S1 residual. Window: weeks ending 2018-01-05 to 2026-09-25. |
| H3 Nasdaq funds | ProShares file; `yahoo_ndx_daily.csv`; `yahoo_qqq_daily.csv` | TQQQ (3), QLD (2), QID (-2), SQQQ (-3). AUM(t-1) = `aum`; r(t) = NDX close-to-close. **No -1x Nasdaq fund (PSQ) is in the pack, so -1x is absent.** Denominator = QQQ close x volume. |
| H3 S&P funds (dollars only) | ProShares file; `yahoo_gspc_daily.csv` (new Yahoo pull, A2) | UPRO (3), SSO (2), SDS (-2), SPXU (-3); r = S&P 500 close-to-close. SH (-1x) is not in the pack. |
| H3 semis funds (proxy; 2025 on) | reconstructed shares file; `4_leveraged_etf_shares/yahoo_daily_close_split_adjusted.csv`; `yahoo_smh_daily.csv`, `yahoo_soxx_daily.csv` | SOXL (3), SOXS (-3). AUM(t-1) = reconstructed shares(t-1) x split-adjusted Yahoo close(t-1), with the close as a NAV proxy. r = `^SOX`. Denominator = SMH + SOXX close x volume. |
| Fixture | `proshares_TQQQ_historical_nav_2010_now_upload.csv` (separate upload, ProShares historical NAV file) | Equal to the pack's TQQQ `shares_out` and `nav` on all 2,239 overlapping days; used as a test. |
| 2026 descriptive and charts only | `2_retail_flow/retail_proxy_weekly_2025_now.csv` (`net_bullish_lev_flow_usd_m`), `1_hedge_fund_positioning/hf_positioning_quoted_figures_sep_nov_2026.csv`, `2_retail_flow/retail_flow_quoted_figures_sep_nov_2026.csv` | Timeline context only, never spliced into a series. |
| Not used | Google Trends files, `proshares_bull_bear_indicator_daily_2010_now.csv`, `etfcom_daily_net_flows_usd_m_2025_now.csv`, and the ProShares USD, SSG, ROM, REW, ANTU, ANTY rows | Not named in the pre-registration. Using them would be a change of measure, not a mapping. |
