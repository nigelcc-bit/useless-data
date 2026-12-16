# PREREG: Does a bank bear market signal S&P 500 downside?

Written 15 Dec 2026. Committed and hash-locked before any bank or S&P 500 data is downloaded or any statistic is computed.
Folder: `quick-lookups/2026-12-15-bank-bear-signal/`.

Nothing here is a trading recommendation.

## Question

When US bank stocks enter a bear market while the S&P 500 does not, does the S&P 500 do worse afterwards than on comparable days?

## Claim tested

John Roque (22V Research), seen second-hand in an X scan on 15 Dec 2026: bank bear markets are incompatible with a strong broad market, and further equity downside is the base case. The quote was not verified against a primary source. **No number from the X scan is used as an input.** Its three numeric claims are checked descriptively at the end.

## Data

- **Banks:** KBW Bank Index (Yahoo `^BKX`), daily closes, as far back as Yahoo serves.
  - If Yahoo fails, use IBKR.
  - If `^BKX` history starts after 2000, also use KBE (2005 onward) as a robustness line only, and say so.
  - KBE is in the robustness grid whatever the BKX start date, if it is available.
- **S&P 500:** Yahoo `^GSPC`, daily closes, over the same span.
- **Calendar:** both series are aligned on common trading dates. Price index closes only, no dividends.
- **Recorded:** the first and last date of each series, in RESULT.md.
- **Sample start:** the first day with 252 prior common sessions for both series. Drawdowns need the full lookback.

## Definitions (fixed now)

- **Drawdown** on day t = close(t) / max(close over the 252 trading days ending at t, inclusive) - 1.
- **Bank bear day:** BKX drawdown <= -20%.
- **Divergence episode start:** the first bank-bear day on which the S&P 500 drawdown is > -20% (less than 20% below its own 252-day max).
- **Re-arming:** after an episode starts, no new episode can start until either:
  - (a) BKX has closed with drawdown >= -10% (within 10% of its 252-day max) on some day after the start, or
  - (b) 126 trading days have passed since the start.
  The first qualifying day after re-arming starts the next episode.
- **Episode list:** every episode, with its start date and both drawdowns, is written to `outputs/episodes.csv` and printed before any forward return is computed. The code computes the list first and the outcomes in a separate later step.
- **Bank bear length (descriptive):** trading days from the episode start to the first later day with BKX drawdown >= -10%. Censored if not reached by the last date. Reported as a median, with censored episodes counted separately.

## Outcomes (from the episode start close)

| Code | Outcome | Measured at |
|---|---|---|
| **O1** | S&P 500 return | 21, 63 and 126 trading days |
| **O2** | S&P 500 falls a further 10% or more: min(close over t+1 to t+h) <= 0.90 x close(t) | h = 21, 63 and 126 (the verdict uses 126) |
| **O3** (descriptive) | S&P 500 enters a bear market: S&P drawdown <= -20% on some day in t+1 to t+252 | 252 |

- An episode enters a horizon only if all h forward days exist. A live or recent episode without a full horizon is excluded from that horizon, and the exclusion is reported.

## Benchmarks

- **Unconditional:** every day from the sample start with the full forward horizon.
- **Matched:** every such day where the S&P 500 drawdown is in (-20%, 0] and BKX is NOT in a bank bear (BKX drawdown > -20%).
- **Placebo (significance), for each horizon h:**
  - Draw n days without replacement from the matched pool, 5,000 times, numpy seed 7, where n is the number of episodes with that horizon.
  - **O1 p** = share of draws whose mean return is <= the episode mean (one-sided, lower).
  - **O2 p** = share of draws whose O2 rate is >= the episode O2 rate (one-sided, higher).
- **O2 interval:** Beta(1 + k, 1 + n - k), 5th to 95th percentile (90% interval), where k is the episodes that fell a further 10%.

## Verdict (primary rule, threshold 20%)

- **SUPPORTED:** both of these hold:
  - the O1 126-day episode mean is below the matched mean with placebo p < 0.05;
  - the O2 (126-day) 90% interval lies entirely above the matched O2 rate (its 5th percentile is above the matched rate).
- **KILLED:** both of these hold:
  - the O1 placebo p > 0.20 at all three horizons;
  - the O2 (126-day) 90% interval contains the matched O2 rate.
- **WEAK:** anything in between.
- **INCONCLUSIVE** (overrides the above): fewer than 8 episodes with the 126-day horizon.
- The verdict uses raw placebo p-values. BH-adjusted p-values are reported alongside them (see "Trials").
- Per RESEARCH_PROTOCOL rule 6, with fewer than 10 episodes the full event list is printed.

## Robustness (counted as trials, reported, not used to change the verdict)

Each line re-runs the episode rule and the six tests (O1 and O2 at 21, 63 and 126 days) with one change:

1. Bank-bear threshold of **15%**. The S&P condition stays at > -20%, and re-arming stays at BKX within 10%.
2. Bank-bear threshold of **25%**. Same otherwise.
3. **KBE in place of BKX** at 20%, if Yahoo serves KBE. The sample starts with KBE's first full 252-day lookback.
4. **Episodes since 2000 only**, with the primary rule. Episodes and benchmark days both start on 2000-01-03 or later.

No threshold is picked as "best". The verdict comes only from the primary rule. Per selection-haircut, the grid is reported as a count of variants tried, not as a menu.

## Trials

- **Primary:** 6 p-values (O1 and O2 at 3 horizons).
- **Robustness:** up to 4 lines x 6 = 24 p-values.
- **Total:** up to 30, every one in `outputs/trials.csv`, including any that cannot be computed (logged with a reason).
- **Multiple testing:** Benjamini-Hochberg across all of them, q = 0.10 (RESEARCH_PROTOCOL rule 5).
- Killed claims go to `outputs/killed_hypotheses.md`.

## Current case (descriptive, not tested)

- The latest BKX and S&P 500 closes and their 252-day drawdowns.
- Whether a divergence episode is live, and its start date.
- A drawdown-anatomy profile for both indices: depth, trading days since the 252-day high, speed (depth per day) and 21-day realised volatility.

**Checks of the X scan's claims (descriptive, each marked "matches", "does not match" or "cannot be compared"):**
1. "KBW Bank Index down more than 20% from summer highs": the latest BKX close against its maximum close from 1 Jun to 31 Aug 2026.
2. "Banks and the S&P 500 have moved opposite only nine times in 34 years": our episode count since 1992 under the primary rule. Our definition may differ from the source's, which is unknown, so a mismatch is noted rather than treated as an error.
3. "Bank bears median about 55 trading days": our median bank bear length.

## Limitations, known now

- **Small n:** the number of episodes is likely to be small.
- **Overlapping regimes:** episodes can cluster within one bear market, so they are not independent.
- **Index changes:** BKX's constituents change over time.
- **Survivorship in the bank index:** failed banks leave the index.
- **Unadjusted closes:** price-only closes ignore dividends. Bank yields are high, so price-only BKX drawdowns overstate total-return drawdowns.
