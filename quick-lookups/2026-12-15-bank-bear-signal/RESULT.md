# Does a bank bear market signal S&P 500 downside? (result)

Run 15 Dec 2026. Pre-registration: [`PREREG.md`](PREREG.md), hash-locked and committed in `d45db66` before any data was downloaded. Nothing here is a trading recommendation.

```
VERDICT: WEAK | confidence 55%
Claim: when bank stocks enter a bear market but the S&P 500 does not, the S&P 500 does worse afterwards (22V Research, via X, second-hand)
Method: 19 divergence episodes since 1994; S&P outcomes vs matched days (S&P 0-20% off its high, banks not in a bear); placebo of 5,000 random draws, seed 7
Data: Yahoo ^BKX 1993-02-22 to 2026-12-14, ^GSPC to 2026-12-14 | Trials counted: 30 (BH q = 0.10)
```

**Returns were not worse after these episodes, but sharp further drops were more common.**
- **Returns:** the S&P 500 averaged **+6.8%** over 126 days after an episode start, against +4.5% on matched days. The placebo p-values are 0.14, 0.97 and 0.86 at 21, 63 and 126 days, so the returns leg of SUPPORTED fails. The 21-day p is below 0.20, so the KILLED rule is not met either.
- **Further falls:** a further fall of 10% or more within 126 days followed **7 of 18 episodes (38.9%)**, against **22.2%** of matched days. The 90% interval is **23.0% to 58.2%**, which lies above the matched rate.
- **Result:** one leg of SUPPORTED holds and the other fails, so the rule gives **WEAK**.
- The gap is largest at short horizons. A further 10% fall within 21 days followed **27.8%** of episodes, against **2.7%** of matched days (BH p < 0.001).
- **Rival explanation:** many starts fell inside stress already under way (2007-08, March 2020, 2022). The matched pool does not control for volatility, so part of the excess tail risk may be high-volatility regimes rather than banks.

## Method in three lines

1. **Episode:** BKX closes at least 20% below its 252-day high while the S&P 500 is less than 20% below its own. Re-arming waits until BKX is back within 10% of its high, or 126 trading days have passed.
2. **Outcomes from the start close:** S&P return at 21, 63 and 126 days (O1), a further fall of 10% or more (O2), and an S&P bear within 252 days (O3, descriptive).
3. **Comparison:** episodes vs matched days. The placebo draws the same number of matched days 5,000 times. O2 also gets a Beta(1,1) 90% interval.

## Data stamp

| Series | Source | First | Last | Rows |
|---|---|---|---|---|
| KBW Bank Index | Yahoo `^BKX` | 1993-02-22 | 2026-12-14 | 8,510 |
| S&P 500 | Yahoo `^GSPC` (Yahoo served 1970 onward with `period1=0`) | 1970-01-02 | 2026-12-14 | 14,360 |
| SPDR S&P Bank ETF (robustness only) | Yahoo `KBE` | 2005-11-15 | 2026-12-14 | 5,302 |

- The sample starts on **1994-02-16**, the first day with a full 252-day lookback for both series.
- All figures use price-only closes.
- No number from the X scan was used as an input.

## Episodes (primary rule; listed in `outputs/episodes.csv` before outcomes were computed)

| Start | BKX dd | S&P dd | S&P 21d | S&P 63d | S&P 126d | Further 10% fall (126d) | S&P bear (252d) | Bank bear length (days) |
|---|---|---|---|---|---|---|---|---|
| 1998-08-26 | -20.3% | -8.6% | -3.6% | +9.1% | +14.2% | yes | no | 91 |
| 1999-09-21 | -21.1% | -7.8% | -1.4% | +8.5% | +14.2% | no | no | 27 |
| 1999-12-20 | -20.3% | -1.1% | +1.9% | +5.3% | +4.1% | no | no | 108 |
| 2007-11-02 | -20.3% | -3.5% | -3.1% | -11.5% | -6.1% | yes | yes | 546 |
| 2008-05-06 | -27.3% | -9.4% | -1.0% | -9.4% | -31.9% | yes | yes | 420 |
| 2009-08-28 | -42.4% | -19.8% | +3.1% | +6.1% | +8.7% | no | yes | 88 |
| 2010-06-30 | -20.4% | -15.3% | +6.9% | +11.1% | +22.2% | no | no | 122 |
| 2011-08-02 | -20.1% | -8.0% | -2.8% | -0.1% | +5.6% | yes | no | 155 |
| 2012-02-01 | -22.2% | -2.9% | +3.4% | +5.9% | +3.9% | no | no | 29 |
| 2016-01-15 | -20.9% | -11.8% | +2.5% | +11.4% | +15.1% | no | no | 149 |
| 2018-12-10 | -21.7% | -10.0% | -1.6% | +6.6% | +9.2% | yes | no | 94 |
| 2020-03-03 | -20.2% | -11.3% | -17.7% | +2.6% | +16.5% | yes | yes | 214 |
| 2020-08-31 | -32.8% | -0.2% | -3.9% | +3.5% | +9.1% | no | no | 88 |
| 2022-04-14 | -20.9% | -8.4% | -8.8% | -12.8% | -18.4% | yes | yes | 473 |
| 2022-10-25 | -30.7% | -19.5% | +4.4% | +5.2% | +7.2% | no | yes | 340 |
| 2023-04-27 | -31.5% | -3.9% | +1.7% | +10.8% | +0.0% | no | no | 214 |
| 2023-10-26 | -36.2% | -9.8% | +10.0% | +19.1% | +23.7% | no | no | 88 |
| 2025-04-03 | -20.6% | -12.2% | +4.7% | +15.4% | +24.4% | no | no | 26 |
| **2026-12-10 (live)** | -21.1% | -9.9% | n/a | n/a | n/a | n/a | n/a | censored |

## Results (primary rule, 18 episodes with full horizons)

| Test | Episodes | Matched days | All days | Placebo p | BH p |
|---|---|---|---|---|---|
| O1 S&P return, 21d | **-0.30%** | +0.66% | +0.81% | 0.139 | 0.379 |
| O1 S&P return, 63d | **+4.82%** | +2.10% | +2.47% | 0.975 | 1.000 |
| O1 S&P return, 126d | **+6.77%** | +4.53% | +5.06% | **0.862** | 1.000 |
| O2 further 10% fall, 21d | **27.8%** (5 of 18) | 2.7% | 4.4% | <0.001 | **<0.001** |
| O2 further 10% fall, 63d | **38.9%** (7 of 18) | 11.9% | 14.7% | 0.002 | **0.024** |
| O2 further 10% fall, 126d | **38.9%** (7 of 18); 90% interval 23.0% to 58.2% | 22.2% | 24.1% | 0.084 | 0.361 |
| O3 S&P bear within 252d (descriptive) | 33.3% (6 of 18); 90% interval 18.8% to 53.0% | 16.1% | 24.8% | n/a | n/a |

Placebo p-values are one-sided:
- **O1:** the share of draws with a mean at or below the episode mean.
- **O2:** the share of draws with a rate at or above the episode rate. The 21-day O2 had no draw as extreme, so its p is below 1/5,000.

**Verdict inputs:**

| Leg | Required | Result |
|---|---|---|
| SUPPORTED | O1 126d below matched with p < 0.05 | **no** (above, p 0.862) |
| SUPPORTED | O2 interval above matched | **yes** |
| KILLED | O1 p > 0.20 at all horizons | **no** (21d p 0.139) |
| KILLED | O2 interval contains matched | **no** |

One SUPPORTED leg holds and the other fails, and KILLED is not met, so the verdict is **WEAK**.

## Robustness (reported; does not change the verdict)

| Line | Episodes (126d) | O1 126d: episodes vs matched (p) | O2 126d: episodes vs matched (p) | O2 21d (BH p) |
|---|---|---|---|---|
| Threshold 15% | 38 | +5.71% vs +4.24% (0.851) | 31.6% vs 22.4% (0.129) | 7.9% vs 2.2% (0.228) |
| Threshold 25% | 16 | +8.55% vs +4.76% (0.956) | 25.0% vs 22.1% (0.484) | 6.25% vs 2.9% (0.711) |
| KBE instead of BKX (2006 onward) | 17 | +7.87% vs +4.23% (0.977) | 35.3% vs 25.3% (0.241) | 11.8% vs 3.4% (0.379) |
| Episodes since 2000 | 16 | +5.64% vs +2.98% (0.893) | 37.5% vs 25.9% (0.215) | 25.0% vs 3.0% (**0.012**) |

- **126-day returns:** every line shows them at or above the matched days.
- **Further falls:** every line shows a higher further-fall rate than the matched days. The 21-day gap survives BH only in the primary rule and the since-2000 line.
- The verdict uses only the primary rule. No threshold was chosen as "best" (selection-haircut: 5 rule variants tried).

## Trial count

**30 p-values:**
- 5 rules: the primary rule plus 4 robustness lines.
- 6 tests each: O1 and O2 at 21, 63 and 126 days.

Benjamini-Hochberg is applied across all 30 at q = 0.10. **Three survive, all of them further-fall (O2) tests:**
- primary rule, 21 days;
- primary rule, 63 days;
- since-2000 line, 21 days.

No return (O1) test survives. Full table: `outputs/trials.csv`.

## 2026 case (descriptive, not tested)

| Index | Last close (2026-12-14) | 252-day high | Drawdown | Days since high | Speed | 21-day realised vol |
|---|---|---|---|---|---|---|
| KBW Bank Index | 148.50 | 193.91 (2026-08-14) | **-23.4%** | 84 | -0.28% a day | 22.0% |
| S&P 500 | 6,984.58 | 7,818.93 (2026-10-06) | **-10.7%** | 48 | -0.22% a day | 27.3% |

- **A divergence episode is live.** It started on **2026-12-10**, with BKX at -21.1% and the S&P 500 at -9.9%.
- It is two trading days old, so it has no outcomes yet. It is not in any test.

**Checks of the X scan's claims against our data:**
1. "KBW Bank Index down more than 20% from summer highs": the BKX summer (Jun-Aug) high close was 193.91 on 2026-08-14, and the latest close is 23.4% below it. **Matches.**
2. "Banks and the S&P 500 have moved opposite only nine times in 34 years": our rule finds 19 episodes since 1994, including the live one. **Does not match.** The source's definition is unknown, and "moved opposite" may not mean our bank-bear divergence rule, so this is a definitional mismatch rather than evidence the claim is wrong.
3. "Bank bears median about 55 trading days": our median bank bear length is **115 trading days** (18 completed episodes; 1 censored). It is measured from the episode start to BKX regaining within 10% of its 252-day high. **Does not match** under our definition; the source's start and end points are unknown.

## Limitations

- **Small n:** 18 scored episodes. The O2 interval is wide (23.0% to 58.2%).
- **Overlapping regimes:** several episodes sit inside one bear market (2007-08, 2022-23), so they are not independent and the effective n is smaller.
- **No volatility control:** the matched pool doesn't control for volatility, and episode starts often come in high-volatility periods. That may explain part of the short-horizon further-fall gap.
- **Index changes:** BKX's constituents change, and failed banks leave the index (survivorship).
- **Price-only closes:** bank dividends are not included, so BKX drawdowns are overstated compared with total return.

## Files

- **`run.py`:** fetches Yahoo data, lists the episodes, computes outcomes, the placebo tests and BH, and draws the charts. It reruns end to end; seed 7.
- **`data/`:**
  - `bkx_gspc_close.csv`
  - `kbe_close.csv`
  - `episodes_primary_outcomes.csv`
- **`outputs/`:**
  - `episodes.csv`
  - `episodes_all_rules.csv`
  - `trials.csv`
  - `results.json`
  - `killed_hypotheses.md`
  - `c1_drawdowns_episodes.png`
  - `c2_forward_returns.png`
  - `c3_o2_rate.png`
  - `c4_episode_table.md`
