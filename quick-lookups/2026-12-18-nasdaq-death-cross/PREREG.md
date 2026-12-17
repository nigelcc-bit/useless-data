# PREREG: Nasdaq death cross vs drawdown-matched days

Written 17 Dec 2026, about 13:30 UTC (08:30 ET). It is committed and hash-locked before any forward return is computed. The folder date (18 Dec) follows the brief.
Folder: `quick-lookups/2026-12-18-nasdaq-death-cross/`.

Nothing here is a trading recommendation.

## Question

After a Nasdaq death cross (50-day SMA crossing below the 200-day SMA), are forward returns any different from returns after a drawdown of the same size that had no cross?

The claim at stake, seen second-hand on X and not verified at source: Pál Darabos (MIOS) reports a one-year NDX return of +20.46% after crosses, against +20.63% after similar declines.

If there is no difference, the cross carries no information beyond the drawdown itself.

## What was seen before this file was written

**Data pulled on 17 Dec 2026, from 13:12 UTC.** Details are in `data/SOURCES.md`.
- **Yahoo:** `^IXIC`, `^NDX` and `^DJI`, through 16 Dec 2026.
- **FRED:** `NASDAQCOM`, `NASDAQ100` and `FEDFUNDS`.
  - Read through the FRED API (Firecrawl's FRED provider), because `fredgraph.csv` reset the connection from this session.
  - `fed-watchers` was not read. FRED `FEDFUNDS` was pulled directly, which the brief allows.

**Splice check, NDX:** FRED `NASDAQ100` against Yahoo `^NDX`, over 10,318 common days.
- They differ by more than 0.5% on 201 days, all in 1986-2005, up to 2.50% (2001-09-26).
- In 2003-05 the same-day correlation of daily returns is 0.90. With FRED leading one day it is -0.06, and lagging one day it is -0.14.
- So the disagreement is not a clean one-day shift. The two sources agree from 2006.
- The data note the brief cites was not found in `studies/2026-11-exhaustion-model/README.md`.

**Composite check:** FRED `NASDAQCOM` against Yahoo `^IXIC` differ by more than 0.5% on 108 days, mostly 1981-85 and 2003-04, up to 4.68% (1984-12-10).

**Live facts, from levels and moving averages only.** No forward return and no event count was computed.

| Item | Composite (FRED) | NDX (splice) | Dow (Yahoo) |
|---|---|---|---|
| Latest death cross | **2026-12-15**; 50/200 gap that day -0.117% | **2026-12-15**; gap -0.371% | none live; last was 2025-04-17; 50-day is 0.68% above the 200-day on 16 Dec |
| 200-day SMA, 20-session change to the cross | +0.42% (rising) | +0.57% (rising) | n/a |
| Close on 15 Dec | 23,106.43 | 25,728.48 | 47,713.51 |
| Close on 16 Dec (latest) | 23,448.50 | 26,252.68 | 47,916.42 |
| Record close | 27,599.89 (2026-10-06) | 31,224.69 (2026-10-06) | 54,349.12 (2026-08-05) |
| Drawdown from record on 15 Dec | -16.28% | -17.60% | |

**Scan figures:**
- The closes the scan gives for "17 Dec" (23,106 and 25,728) are the **15 Dec** closes. No 17 Dec close exists at the time of writing, which is 08:30 ET.
- The drawdowns of "about 16%" and "17.6%" match the 15 Dec closes.
- The scan's "16-17 Dec" cross dates are wrong. Both crosses printed on **15 Dec**.

## Data used in the tests (fixed now)

- **NDX:** Yahoo `^NDX` closes to 2005-12-30, then FRED `NASDAQ100` from 2006-01-02.
  - Kill condition: if FRED and Yahoo differ by more than 0.5% on any NDX raw death-cross date where both exist, Yahoo `^NDX` is used for the whole NDX series, and this is flagged.
- **Composite:** FRED `NASDAQCOM`, with Yahoo `^IXIC` as a cross-check. Raw cross dates that differ between the two sources are listed.
- **Fed funds:** FRED `FEDFUNDS`, monthly effective rate.
- **Index levels:** price indices with no dividends, which is fine for a moving-average cross. Total-return effects are a limitation.
- **End date:** data runs to 2026-12-16, the last close available when this file was written.

## Event definition

- **Death cross on day t:** SMA50(t) < SMA200(t) and SMA50(t-1) >= SMA200(t-1). Both SMAs are of closes and need full windows.
- **Golden cross:** the reverse.
- **Counting rule:** a death cross counts only if a golden cross has occurred since the previous counted death cross, and at least W sessions have passed since that previous counted death cross.
  - W = 21 is the whipsaw filter. W = 0 is the unfiltered variant.
  - A second death cross can only happen after a golden cross, so the golden-cross condition always holds. The filter that actually bites is W.
- **Entry:** at close t+1 (a one-day lag).
- **Forward return at horizon h:** C(t+1+h) / C(t+1) - 1, for h in {21, 63, 126, 252} sessions.
  - An event enters horizon h only if C(t+1+h) exists.
  - The live 2026-12-15 cross has no forward data and enters no test.

## Event sets (variants counted)

| Set | Index | Filter W |
|---|---|---|
| **NDX-21 (primary)** | NDX | 21 |
| NDX-0 | NDX | 0 |
| COMP-21 | Composite | 21 |
| COMP-0 | Composite | 0 |

## Benchmark: drawdown-matched days

- **Drawdown on day t:** C(t) / max(C over the 252 sessions ending t) - 1.
- **Buckets:**

  | Bucket | Drawdown range |
  |---|---|
  | 0-5% | dd > -5%. **Added here**: the brief lists only the next four, and crosses with a shallow drawdown need a bucket. |
  | 5-10% | -10% < dd <= -5% |
  | 10-15% | -15% < dd <= -10% |
  | 15-20% | -20% < dd <= -15% |
  | Over 20% | dd <= -20% |

- **Matching:** each event is matched to the bucket of its drawdown on the cross day t.
- **Pool:** every day in the same index whose drawdown is in the bucket, excluding days within 21 sessions (either side) of any raw death cross in that index.
- **Pool days are measured exactly like events:** entry at close d+1, return C(d+1+h) / C(d+1) - 1.
- **Reuse:**
  - `drawdown_pool` (bear-trap study, `src/inference.py`) supplies the bucket mask, with lookback 252 and the bucket bounds.
  - Forward returns are recomputed with the one-day entry lag for both events and pool days, so the two are like for like.
  - `stratified_placebo_p` (same file) is used unchanged, with B = 5,000 and seed 7.
- **Two-sided p:** `stratified_placebo_p` returns P(stratified draw mean >= event mean). The two-sided p is 2 x min(p, 1 - p), capped at 1.
- **Unconditional base rate (reported):** for every day, the mean forward return and the share of positive returns at each horizon. This addresses AEY's "74% on a random day" claim.

## Predictions

**P1. Replication (descriptive).**
- Our event counts should land within 2 of each published count, excluding the live 2026 cross:
  - TheStreet: 22 Composite crosses, 1971-2022, against our Composite counts over 1971-2022;
  - Lucas Costa: 24 NDX crosses since 1986;
  - AEY: 25 NDX crosses since 1986;
  - Kev: 13 NDX crosses since 2006.
- Reported for both W = 0 and W = 21.
- A mismatch is a definition difference, not a failure. The likely definition behind each source is noted.

**P2. Main test.** Forward returns after the cross are not different from the drawdown-matched pool at 63, 126 and 252 sessions.
- **Tests:** 3 horizons x 4 event sets = 12. A test is significant if its BH-adjusted p <= 0.10.
- **The P2 label is set on the primary set, NDX-21:**
  - **SUPPORTED** if none of its three horizons is significant;
  - **CONTRADICTED** if any is significant in either direction, and the direction is reported.
- **The other three sets** are reported with their own significant / not-significant marks.
- **Secondary line, inside P2 and not a separate test:**
  - the probability of a further fall of 10% or more from the entry close within 63 sessions;
  - the maximum further drawdown within 126 sessions;
  - each for events against the bucket-weighted pool, with Beta(1,1) 90% intervals for the event rates.

**P3. The bulls' conditional.** Crosses with a rising 200-day SMA, SMA200(t) / SMA200(t-20) - 1 > 0, have higher 126-session returns than crosses with a falling 200-day SMA.
- Expected sign: positive.
- **Test:** difference in means, rising minus falling, with a two-sided permutation p (5,000 shuffles, seed 7). One test per event set, so 4 tests.
- Beta(1,1) 90% intervals on each subgroup's share of positive 126-session returns.
- No claim beyond direction.

**P4. The bears' conditional.** Crosses during a hiking cycle have lower 126-session returns, and a deeper further maximum drawdown within 126 sessions, than the rest.
- **Hiking cycle:** FEDFUNDS in month m-1 is at least 0.25 percentage points above FEDFUNDS in month m-7, where m is the cross month. Month m-1 is the last month published before the cross, which allows for the publication lag (indicator-lead-test).
- Expected sign: negative.
- **Test:** difference in 126-session mean returns, hiking minus not, with a two-sided permutation p (5,000 shuffles, seed 7). One test per event set, so 4 tests.
- The maximum-drawdown difference is reported descriptively and not tested.

**P5. The live cross (descriptive).** For the 2026-12-15 NDX cross, report:
- its drawdown at the cross, 200-day slope and hiking flag;
- the rank of its 50/200 gap on the cross day among the primary events.
- **Analogues:** the three nearest primary events on standardised (drawdown, slope, hiking flag), Euclidean distance, with what followed them. Labelled "n = 3, anecdote".

## Tests counted

**20 tests:**

| Prediction | Tests |
|---|---|
| P2 | 12 |
| P3 | 4 |
| P4 | 4 |

Benjamini-Hochberg at q = 0.10 across all 20 (`core/stats/fdr.py`), recorded in `outputs/tests.csv`. P1 and P5 are descriptive.

## Kill conditions

- **Fewer than 10 primary events:** if fewer than 10 NDX-21 events have a 126-session forward return, P3 and P4 are reported as descriptive only, with no labels.
- **NDX splice:** the rule above.

## Re-checks

The live cross is re-read at 21, 63 and 126 sessions after its entry (close 16 Dec 2026). Dates come from the NYSE trading calendar and are written in RESULT.md.

## Limitations, known now

- **Price index:** the indices exclude dividends.
- **Overlapping windows:** forward windows overlap for pool days and for crosses close together, especially the 252-day horizon.
- **Clustering:** crosses cluster in 2000-02 and 2008.
- **Small n.**
- **Breadth:** the "74 sessions of weak breadth" claim cannot be checked, because no constituent data is available here.
- **Skipped skill:** regime-read is optional and is not used.
- **Published figures:** all come from second-hand X posts. None is used as an input.

## Deviation 17 Dec 2026 (D1, handling of unmatchable events)

Written after the first run of `run.py` stopped with an error at the first matched comparison. `outputs/events.csv` had been written before the error but was not read; no test statistic had been computed.

- **D1.** The first counted event in each index falls before 252 sessions of data exist, so it has no 252-session drawdown and no bucket:
  - NDX: 1986-09-19;
  - Composite: 1971-11-22.
- These events are excluded from the P2 matched comparisons and from the further-downside line.
- They stay in the P1 counts and in P3 and P4, which need no bucket.
- Nothing else changes.
