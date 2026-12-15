# PREREG: Oracle FQ2 FY27, is funding the grade?

Written 14 Dec 2026, about 01:00 ET. This is before Oracle reports FQ2 FY27 (quarter ended 30 Nov 2026), which is due after the US close on Mon 14 Dec 2026, with the call at 5pm ET. It is committed and hash-locked before 4pm ET on 14 Dec.
Folder: `quick-lookups/2026-12-14-oracle-funding-grade/`.

Nothing here is a trading recommendation.

## Question

For an AI builder, does the market grade the funding numbers rather than EPS? This lookup tests one event: Oracle FQ2 FY27, scored on the day-1 move (close 14 Dec to close 15 Dec 2026).

**n = 1. This is a scored prediction card, not evidence.** The card is the first row of a later multi-company study (`data/event_log.csv`, written after the print).

## Data used before this file was written

- **Three uploaded files, copied into `data/` unchanged:**
  - `oracle-fq2fy27-expectations-data-sources.md`: sha256 `2f0f388d…`
  - `oracle_fq2fy27_street_expectations.csv`: 35 rows, sha256 `3db8bf88…`
  - `oracle_implied_move.csv`: sha256 `ef811761…`
- **Oracle 10-Q for FQ1 FY27** (quarter ended 31 Aug 2026, signed 11 Sep 2026), SEC accession 0001193125-26-389274. It was read through a web scraper because sec.gov is not reachable directly from this session. A local copy is in `data/raw/` (not committed). The checked figures are in `data/fq1_10q_check.csv`.
- **Yahoo Finance daily prices**, 2 years to 11 Dec 2026 (the last close before the print), for ORCL, SPY, IGV, SMH, ^NDX, QQQ, NVDA, AVGO, MU, CRWV and AMD. Raw JSON is in `data/raw/` (not committed). These were used only for three things:
  - choosing the sector ETF (below);
  - the drawdown figure in "What is already priced";
  - residual volatility.
  No post-print data exists or was seen.
- **Yahoo option chain for the 18 Dec 2026 expiry:** pulled for nothing. Two attempts at about 00:45 ET on 14 Dec returned "Too Many Requests" from Yahoo's crumb endpoint, and the market was closed. **The MarketChameleon 14.9% figure (12 Dec, on the 97.18 close of Fri 11 Dec) is therefore the implied move of record.** No later straddle will replace it.

## FQ1 FY27 context, checked against the 10-Q

| Item | Brief | 10-Q (USD m) | Check |
|---|---|---|---|
| Capital expenditures | 28.5bn | 28,499 | matches |
| Net cash from operating activities | 23.1bn | 23,103 | matches |
| FCF = OCF minus capex | -5.4bn | -5,396 | matches |
| Increase in deferred revenues from customer prepayments with a significant financing component | 11.4bn | 11,363 | matches |
| Remaining performance obligations | 664bn | 664bn (vs 455bn a year earlier) | matches |
| ATM equity issued in FQ1 | not in brief | 141m shares, net proceeds 19.9bn | context only |

The prepayment line is about half of FQ1 OCF (11.4 of 23.1). This is the cfo-lens point that customer prepayments are interest-free financing. **FQ1 FCF of -5.4bn depended on that line.** Without it, FCF would have been about -16.8bn.

## Skills applied

| Skill | Source | Use here |
|---|---|---|
| cfo-lens | `llm-skills/finance-business/cfo-lens.skill`, unzipped to `.claude/skills/` (not committed) | Defines the funding bars: the capex and OCF chain, prepayments as financing, and the next marginal dollar (outside capital, vendor financing, leases) |
| beauty-contest | `llm-skills/qualitative-frameworks/beauty-contest.skill` | "What is already priced", below |
| move-attribution | `llm-skills/finance-business/move-attribution.skill` | Defines the abnormal return for P1 and P2 |
| filing-language-delta | `llm-skills/finance-business/filing-language-delta.skill` | Step 2 only: compares funding and capex language with the 10 Sep call |
| small-sample-truth | `llm-skills/quant-research/small-sample-truth.skill` | Step 2 only: wording of the n = 1 verdicts |

**The bars and predictions below take precedence over anything in a skill.**

## What is already priced (beauty-contest)

**Facts:**
- FQ1 capex was 28.5bn against OCF of 23.1bn, so FCF was -5.4bn even after 11.4bn of customer prepayments.
- RPO is 664bn.
- The FY27 capex guide is 90-95bn.

**Consensus:**
- The headline numbers are tight across four providers: revenue 21.31-21.33bn and EPS 1.88-1.90.
- No consensus exists for capex, FCF or RPO. The capex numbers are a model (Compound, 30.0bn) and guide arithmetic (TIKR, about 20-22bn).

**Priced:**
- Credit is already pricing distress:
  - 5y CDS hit a record 384.87bp on 4 Dec (Reuters/Markit).
  - The 2031 bond yielded 8.47%.
  - CDS sits above the average high-yield spread (Bloomberg via TIKR).
  - S&P rates Oracle BBB-, one notch above junk, and Moody's has a negative outlook (both via TIKR, 12 Dec).
- The stock closed at 97.18 on 11 Dec. That is **60.8% below its 252-day high** (248.15 on 1 Jun 2026) and 50.1% down in 2026 (Yahoo).
- Options price a **14.9%** move, the most in three years (MarketChameleon). CNBC/Cboe put it at 15%, the largest since 2011.

**Positioning:** no holdings, short-interest or flow data was gathered, so positioning is unknown. The "max negative" reading is media framing, not measured positioning.

**Second-level read:** with credit at junk-like levels and a near-record implied move, a "less bad" funding print can lift the stock without any funding bar actually improving.
- **The bars below are absolute, set from the data files.** Relief that funding did not get worse is not scored as "better".
- The stock-specific return is scored on its sign only, and P3 records the size of the move separately.

## Bars (frozen)

All figures are in USD. "Release" means Oracle's FQ2 FY27 press release (investor.oracle.com). "10-Q" means the FQ2 FY27 10-Q, if it is filed before scoring.

| Bar | Source of the bar | Metric (actual) | Classification |
|---|---|---|---|
| **EPS** | 1.89, FactSet mean as of 1 Dec (via Compound, 2 Dec). Zacks 1.88, Visible Alpha 1.90 and Seeking Alpha 1.89 agree within 0.01 | Non-GAAP diluted EPS from the release | **BEAT** if >= 1.93; **MISS** if <= 1.85; else **IN LINE** |
| **Capex** | 22bn, the top of TIKR's guide arithmetic (FY27 guide of 90-95bn less FQ1's 28.5bn, over three quarters, gives about 20-22bn a quarter; TIKR, 12 Dec). **This is not a consensus figure.** | Quarterly "Capital expenditures" from the cash-flow statement (cash capex) | **CAPEX HOT** if > 26bn; **CAPEX CONTAINED** if <= 22bn; else **NEUTRAL** |
| Capex guide (recorded, not scored) | FY27 guide of 90-95bn | Release or call | raised / held / cut |
| **FCF** | -14.4bn, Seeking Alpha (Mott Capital, 13 Dec), taken from a paywalled article's public summary. The aggregator is not named. **Weak source.** | OCF minus capex for the quarter, from the release or 10-Q cash-flow statement | **FCF BETTER** if > -12bn; **FCF WORSE** if < -17bn; else **IN LINE** |
| **Outside funding** | The 20bn capital-raise cap through FY2030, excluding refinancing, set at the 28 Oct Investor Day (TIKR, 12 Dec). It was reported as completed in Nov with 10bn of bonds and 10bn of stock (TIKR, Reuters headline of 20 Nov; neither was re-read here) | Management statements in the release, the call, or the 10-Q, quoted verbatim with speaker and source | See the rule below |
| RPO (descriptive, not scored) | 664bn at end FQ1 (10-Q) | RPO in the release | Record the q/q change in bn and % |
| Implied move | **14.9%**, MarketChameleon, 12 Dec, on the 97.18 close. The Yahoo straddle was unavailable (see above) | Used in P3 | |

**Outside-funding rule:**
- **FUNDING WORSE** if management does any of these:
  - raises the 20bn cap;
  - announces, or signals as planned, new external debt or equity beyond the cap (refinancing of maturing debt does not count);
  - announces or quantifies a new or larger vendor-financing, off-balance-sheet lease or special-purpose-vehicle arrangement, presented as a way to fund capex. "Materially" means it is stated or quantified by the company, not inferred from a line moving.
- **FUNDING HELD** if management explicitly reaffirms no further external raises beyond the cap, and nothing in the WORSE list applies.
- **UNCLEAR** otherwise, including silence, or language that neither reaffirms nor breaks the cap.
- If statements point both ways, **WORSE takes precedence**.
- Only the verbatim quote is scored. A paraphrase is never upgraded into a stronger claim.

**Funding score** = (+1 FUNDING HELD, -1 FUNDING WORSE, 0 UNCLEAR) + (+1 CAPEX CONTAINED, -1 CAPEX HOT, 0 NEUTRAL) + (+1 FCF BETTER, -1 FCF WORSE, 0 IN LINE). The range is -3 to +3.

**EPS direction** = +1 for BEAT, -1 for MISS, 0 for IN LINE.

## Return definitions (move-attribution)

- **Window:** close Mon 14 Dec 2026 to close Tue 15 Dec 2026. Yahoo adjusted closes. Any after-hours move on 14 Dec is reported separately, labelled, and not scored.
- **Model:** r_ORCL = a + b_m * r_SPY + b_s * (r_IGV - r_SPY) + e. This is daily simple returns, OLS, over the 252 trading days ending 14 Dec 2026.
- **Abnormal return (scored):** AR = r_ORCL(15 Dec) - [b_m * r_SPY(15 Dec) + b_s * (r_IGV - r_SPY)(15 Dec)]. The intercept is excluded. The z-score is AR divided by the estimation-window residual standard deviation, and is reported but not scored.
- **Sector ETF: IGV** (iShares Expanded Tech-Software). It was chosen before the print on fit:
  - Over the 252 days to 11 Dec 2026, the market-plus-sector model gives R² **0.471** with IGV and **0.333** with SMH.
  - The residual SD is 2.85% a day with IGV and 3.20% with SMH.
  - ORCL's correlation is 0.63 with IGV and 0.52 with SMH.
- **Style factors are omitted.** The move-attribution skill includes Fama-French and momentum factors, but Ken French's daily data for Dec 2026 will not be published in time. This is a disclosed deviation from the skill.
- **Robustness lines (reported, not scored):**
  1. Raw ORCL minus ^NDX.
  2. AR re-estimated with SMH in place of IGV.
  If either robustness line has the opposite sign to the scored AR, the card says so next to the verdict.
- **Peers (descriptive):** NVDA, AVGO, MU, CRWV and AMD, each as a raw return minus ^NDX over the same window.

## Predictions (frozen)

- **P1, the claim.** When the funding score is not 0, sign(AR) = sign(funding score).
  - SUPPORTED-ONCE if the signs match.
  - CONTRADICTED-ONCE if they differ.
  - UNTESTABLE if the funding score is 0, or AR is exactly 0.
- **P2, EPS secondary.** If the EPS direction and the funding score have opposite non-zero signs, then sign(AR) = sign(funding score).
  - SUPPORTED-ONCE if the return follows funding.
  - CONTRADICTED-ONCE if it follows EPS.
  - UNTESTABLE if either is 0 or the two agree. Agreement is recorded as such.
- **P3, descriptive.** Is the realised absolute raw ORCL return, close 14 Dec to close 15 Dec, bigger or smaller than the 14.9% implied move? Reported as BIGGER or SMALLER with the ratio. No verdict label.

**Scoring rules:**
- n = 1. The verdict labels are only SUPPORTED-ONCE, CONTRADICTED-ONCE or UNTESTABLE. No rate, interval or generalisation is claimed from one event (small-sample-truth: one success out of one trial is a very wide interval).
- Sign is scored even when |AR| is small. If |z| < 1, the card flags the AR as within normal daily noise.

## Variants counted

- **Sector ETF:** two candidates were considered (IGV and SMH). One was chosen on pre-print fit, and the other is kept as robustness line 2.
- **Implied-move source:** eight sources are listed in `oracle_implied_move.csv`. The brief named MarketChameleon as primary in advance.
- Nothing else was tried.

## Limitations, known now

- n = 1.
- **The FCF bar comes from one unnamed aggregator,** cited in a paywalled article's summary.
- **The capex bar is guide arithmetic, not a consensus.** Compound's model (30.0bn) would put the line in a different place.
- The funding bar depends on management wording, which is a judgement call. The rule above fixes the categories in advance, but not the reading.
- One-day windows are contaminated by any same-day macro or sector news on 15 Dec. Any such news found is listed next to the verdict.
- RPO is descriptive only.

## Deviation 15 Dec 2026 (data source only)

Written about 00:05 UTC on 15 Dec 2026 (19:05 ET on 14 Dec), after the print and before the 15 Dec US open. No 15 Dec regular-session price has been seen.

- **Price source changes from Yahoo Finance to Interactive Brokers** (IBKR connector, `get_price_history`, contract ORCL 272800 on NYSE/SMART), at Nigel's request. This applies to every price used for scoring: ORCL, SPY, IGV, SMH, the ^NDX robustness line and the peers, and to the 252-day estimation window. The after-hours move on 14 Dec is taken from IBKR bars with `outside_rth = true`.
- IBKR daily bars are unadjusted for dividends. If an ex-dividend date falls inside the estimation window or the event window for any ticker, the run-2 script records it and adjusts that return by the cash dividend; it does not switch back to Yahoo.
- If IBKR does not cover an instrument (e.g. the ^NDX index), run 2 uses the nearest IBKR listing (QQQ for ^NDX) and labels the substitution, or falls back to Yahoo for that instrument only and says so.
- **Nothing else changes:** bars, thresholds, predictions, the return window, the model, the sector ETF (IGV), the robustness lines and the implied move of record (14.9%) are exactly as locked above.
