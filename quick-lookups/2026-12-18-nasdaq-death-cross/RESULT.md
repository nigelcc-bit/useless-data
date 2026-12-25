Version: v3, 2026-12-25

# Nasdaq death cross vs drawdown-matched days (result)

**v3 changes the ledger label of P3 (rising 200-day average), not a number or a test.** It goes from killed to **inconclusive**: 17 against 8 cases could only find a gap near 20 points. See [P3: could the test have found it?](#p3-could-the-test-have-found-it-v3-25-dec-2026).

**v2 changes the reading of P2, not a number or a test.** The pre-registered label stays SUPPORTED. The reading is now **INCONCLUSIVE**, because the test would flag a true one-year gap of 10 points only about 29% of the time. See [`REVISIONS.md`](REVISIONS.md); v1 is in [`versions/v1/`](versions/v1/RESULT.md), v2 in [`versions/v2/`](versions/v2/RESULT.md).

Run 17 Dec 2026, data to the 16 Dec 2026 close.
- **Pre-registration:** [`PREREG.md`](PREREG.md), hash-locked in `121b48a` before any forward return was computed, plus one dated deviation (D1).
- **Data:** [`data/SOURCES.md`](data/SOURCES.md).
- **Charts:** [`outputs/CHARTS.md`](outputs/CHARTS.md).

Nothing here is a trading recommendation.

```
VERDICT P2 | n = 24 (NDX-21, primary)
pre-registered rule: SUPPORTED
reading after the power check: INCONCLUSIVE. No gap found; a gap of up to about 10 points either way is not ruled out
Ruled out at 90% (252 sessions): crosses doing worse than matched days by more than 8.3 points, or better by more than 12.3 points
Claim: after an NDX death cross, forward returns are not different from drawdown-matched days at 63, 126 and 252 sessions
Numbers: 63d +5.76% vs +7.12% matched (BH p 0.845); 126d +11.16% vs +10.33% (BH p 0.845); 252d +21.67% vs +19.87% (BH p 0.845)
Method: entry at close t+1; drawdown-matched pool by 252-session drawdown bucket, days within 21 sessions of any cross excluded; stratified placebo B = 5,000, seed 7, two-sided; BH q = 0.10 over 20 tests
Data: Yahoo ^NDX 1985-10-01 to 2026-12-16 (splice kill condition fired, so Yahoo throughout); FRED NASDAQCOM, FEDFUNDS
Variants counted: 4 event sets (NDX/Composite x whipsaw filter 0/21), 4 horizons, 20 tests; none significant after BH (lowest BH p 0.703)
```

```
P3 (bulls' conditional, rising 200-day): direction OPPOSITE to expected; not significant | n = 25 (17 rising, 8 falling)
126d mean +10.9% rising vs +14.7% falling; difference -3.75 pts, permutation p 0.690, BH p 0.845
reading (v3): INCONCLUSIVE. 90% range -20.0 to +12.5 pts; a 5-point gap would be found about 15% of the time
```

```
P4 (bears' conditional, hiking cycle): direction as expected; not significant | n = 25 (8 hiking, 17 not)
126d mean +4.3% hiking vs +15.8% not; difference -11.43 pts, permutation p 0.211, BH p 0.703; max further drawdown -12.4% vs -7.6% (descriptive)
```

```
P1 (replication): 3 of 4 published counts within 2; TheStreet's Composite count is not (22 published, 32 ours)
P5 (live cross, descriptive): 15 Dec 2026, drawdown -17.6%, 200-day rising (+0.57%), hiking flag on (at the 25bp threshold exactly)
```

**Conclusion.** No sign that the cross carries information beyond the drawdown it arrives with, and not enough data to rule out a moderate effect in either direction.
- **Returns:** after 24 NDX crosses, returns were within about two percentage points of ordinary days at the same drawdown, at every horizon. None of the 20 tests survives correction.
- **Darabos claim:** the figure quoted on X (+20.46% after crosses, +20.63% after similar declines) is reproduced in substance. We get **+21.67%** after crosses against **+19.87%** on matched days, at 252 sessions.
- **What both camps are really arguing about:** the drawdown, not the cross. Ordinary days 15-20% off a high have historically been followed by above-average returns.
- **The two conditionals:**
  - **Bulls (rising 200-day):** points the wrong way.
  - **Bears (hiking cycle):** points the right way, but rests on 8 events and is driven by 2000.
  - Neither is close to significant.

**Rival explanation.** The crosses that went badly (2000, 2008, 2022) were inside bear markets already under way, and matching on drawdown bucket alone does not separate a bear market from a correction. The 25 events also cluster (2000-02, 2008) and overlap at 252 sessions, so the effective n is smaller than 24.

## Power check (v2, 25 Dec 2026)

Descriptive, run after the result was known, by [`power_check.py`](power_check.py). It re-runs no pre-registered test. The plan gave SUPPORTED to any non-rejection, so the question is what the test could have seen.

**1. False alarms: the test is sound.** On 400 price paths rebuilt from shuffled 20-session blocks of real NDX returns, where a cross means nothing, the locked rule says CONTRADICTED **3.5%** of the time.

**2. Detection: only large gaps.** A gap planted in the 252-session return after every cross is flagged this often (400 paths per cell, so each rate is good to roughly 5 points):

| Planted gap (252 sessions) | Crosses better | Crosses worse | Average |
|---|---|---|---|
| 5 points | 6.5% | 9.0% | **7.8%** |
| 10 points | 24.8% | 33.8% | **29.3%** |
| 15 points | 53.5% | 72.3% | **62.9%** |
| 20 points | 84.5% | 93.5% | **89.0%** |
| 25 points | 95.3% | 99.5% | **97.4%** |

With blocks of 252 sessions instead of 20, the false-alarm rate is 0.8% and detection is slightly lower (21.1% at 10 points, 82.3% at 20).

**3. What the data rule out.** Gaps outside these ranges are rejected at the 10% level:

| Horizon | Gap found | 90% range | 90% range, resampling crosses by calendar year |
|---|---|---|---|
| 63 sessions | -1.36 pts | -6.1 to +3.4 pts | -5.4 to +2.8 pts |
| 126 sessions | +0.83 pts | -6.4 to +8.2 pts | -5.7 to +7.3 pts |
| 252 sessions | +1.80 pts | **-8.3 to +12.3 pts** | -9.2 to +13.0 pts |

- **Limits of the check:** a simulated path replaces the six NDX P2 p-values in the 20-test family. The other 14 are held at their published values, because the paths carry no Composite or fed-funds series.
- **Files:** `outputs/power_detection.csv`, `outputs/power_range90.csv`, `outputs/power_paths.csv`, `outputs/power_check.json`.

## P3: could the test have found it? (v3, 25 Dec 2026)

Descriptive, run after the result was known, by [`kill_power_check.py`](kill_power_check.py) (output: `outputs/kill_power_check.json`). It re-runs no pre-registered test. **The smallest effect that matters was chosen after the result was known.**

- **Smallest effect that matters:** the rising group doing better by **5 points** over 126 sessions.
- **Gap found:** -3.75 points, the wrong way. **90% range: -20.0 to +12.5 points** (17 against 8 cases).
- **Chance of finding it:** **15%**. A gap of 10 points would be found 35% of the time, and it takes a gap near **20 points** to be found 80% of the time.
- **Reading: INCONCLUSIVE.** The bulls' conditional is unproven, not revived: the point estimate still goes against it.

Kill basis: ud-nasdaq-death-cross-rising-200 | smallest effect that matters 5 points over six months | 90% range -20.0 to +12.5 points | chance of finding it 15%

## Published claims vs our numbers

| Source (second-hand, via X) | Their claim | Ours | Match? | Likely definition difference |
|---|---|---|---|---|
| TheStreet | 22 Composite crosses, 1971-2022 | **32** (same with W = 0 or 21) | **No** (off by 10) | Probably a stricter filter: for example a minimum time above the 200-day before a cross counts, or closes only after the 200-day turns down. Not stated in the claim. |
| Lucas Costa | 24 NDX crosses since 1986 | **25** | Yes (within 2) | Close; may exclude the 1986 cross before a full year of data |
| AEY | 25 NDX crosses since 1986 | **25** | Yes | Same rule |
| AEY | "74% on a random day" | NDX share of positive returns on any day: **74.1%** at 126 sessions, **82.4%** at 252 | Yes, if their horizon is 6 months | Horizon not stated |
| Kev | 13 NDX crosses since 2006 | **13** | Yes | Same rule |
| Pál Darabos (MIOS) | NDX 1-year +20.46% after crosses vs +20.63% after similar declines | **+21.67%** vs **+19.87%** (252 sessions, bucket-matched) | Yes in substance: no meaningful gap either way | Likely a different matching rule and window |

The brief gave only counts for Costa, AEY and Kev, so their averages and hit rates are not compared here.
- **Our NDX 252-session hit rate after crosses:** 83.3% (20 of 24), Wilson 95% interval 64.2% to 93.3%.
- **On matched days:** 81.3%.
- **On any day:** 82.4%.

## Scan figures checked

| Scan claim | Our data | Status |
|---|---|---|
| Crosses printed "around 16-17 Dec" | Composite and NDX both crossed on **15 Dec 2026** | **Wrong date**; correct date 15 Dec |
| Composite 23,106 and NDX 25,728 "on 17 Dec" | Those are the **15 Dec** closes (23,106.43 and 25,728.48). On 16 Dec: 23,448.50 and 26,252.68. No 17 Dec close existed when this ran. | **Wrong date**; figures right for 15 Dec |
| Drawdown from the October record about 16% (Composite) and 17.6% (NDX) | 16.28% and 17.60% on 15 Dec, from the 6 Oct records (27,599.89 and 31,224.69) | Matches |
| 200-day SMA rising at the cross | Yes: +0.42% (Composite) and +0.57% (NDX) over the 20 sessions to the cross | Matches |
| Dow has not crossed | 50-day 0.68% above the 200-day on 16 Dec; last Dow death cross was 2025-04-17 | Matches |
| "74 sessions of weak breadth" | Not checked; no constituent data here | Not checked |

## P2 detail (all four event sets)

| Set | Horizon | n | After cross | Matched (bucket-weighted) | Gap | Two-sided p | BH p |
|---|---|---|---|---|---|---|---|
| **NDX-21 (primary)** | 63 | 24 | +5.76% | +7.12% | -1.36 pts | 0.632 | 0.845 |
| **NDX-21 (primary)** | 126 | 24 | +11.16% | +10.33% | +0.83 pts | 0.845 | 0.845 |
| **NDX-21 (primary)** | 252 | 24 | +21.67% | +19.87% | +1.80 pts | 0.761 | 0.845 |
| COMP-21 | 63 | 32 | +5.37% | +3.77% | +1.60 pts | 0.438 | 0.845 |
| COMP-21 | 126 | 32 | +10.41% | +5.84% | +4.57 pts | 0.174 | 0.703 |
| COMP-21 | 252 | 32 | +14.06% | +15.04% | -0.98 pts | 0.844 | 0.845 |

- **The whipsaw filter never bites.** The nearest two raw NDX death crosses are 87 sessions apart, so W = 0 and W = 21 give identical event sets. NDX-0 and COMP-0 therefore repeat NDX-21 and COMP-21 exactly, with the same p-values; see `outputs/tests.csv`.
- **Duplicate tests:** the 20-test BH family therefore holds 10 duplicates. Counting each once would not change any conclusion, because no p-value is near the threshold.

**Further downside (secondary line, NDX-21, not a separate test):**
- **A further fall of 10% or more within 63 sessions:** **25.0%** of crosses (6 of 24; Beta 90% interval 14.0% to 42.0%), against 21.0% on matched days and 22.3% on any day.
- **Maximum further drawdown within 126 sessions:** -9.4% after crosses, against -9.5% on matched days.
- No clear difference on 24 events.

## P3 and P4 groups (n under 10 printed in full)

**P3, falling 200-day (8 events):** 1990-09-05, 2003-02-13, 2005-04-29, 2006-06-15, 2008-07-07, 2015-09-30, 2016-02-04, 2025-04-14.
- 126-session hit rate 87.5% (Beta 90% interval 57.1% to 95.9%).
- Rising 200-day: 76.5% (56.1% to 88.4%).

**P4, hiking cycle (8 events):** 1987-11-05, 1988-10-18, 1994-05-13, 2000-09-22, 2005-04-29, 2006-06-15, 2016-06-28, 2018-12-03.
- The hiking group's mean is pulled down by 2000-09-22 (-52.1% at 126 sessions). Its hit rate is higher, not lower: 87.5% against 76.5%.
- **The rule misses 2022.** The flag uses the last published month, and FEDFUNDS for Feb 2022 (0.08%) was not above Aug 2021. So the 2022-03-02 cross, the "2022 hiking-cycle parallel", is **not** flagged as hiking under the pre-registered rule.

## Primary events (NDX-21)

| Date | Drawdown | Bucket | 200d slope (20 sessions) | Hiking | 63d | 126d | 252d | Further 10% fall (63d) | Max further DD (126d) |
|---|---|---|---|---|---|---|---|---|---|
| 1986-09-19 | n/a | none (under 252 sessions of data; D1) | +1.56% | no | +2.6% | +35.2% | +40.8% | no | -3.3% |
| 1987-11-05 | -28.4% | over 20% | +0.34% | yes | +4.8% | +16.1% | +15.2% | yes | -13.4% |
| 1988-10-18 | -7.8% | 5-10% | +1.50% | yes | +2.0% | +11.7% | +28.0% | no | -7.4% |
| 1990-02-02 | -13.2% | 10-15% | +0.94% | no | +4.1% | -2.4% | +14.7% | no | -2.4% |
| 1990-09-05 | -21.3% | over 20% | -1.14% | no | +4.4% | +38.8% | +47.2% | yes | -13.4% |
| 1992-06-10 | -15.0% | 10-15% | +1.01% | no | +4.0% | +18.3% | +18.8% | no | -4.1% |
| 1994-05-13 | -12.8% | 10-15% | +0.31% | yes | +4.6% | +12.3% | +34.9% | no | -2.4% |
| 1998-01-16 | -12.4% | 10-15% | +1.60% | no | +23.6% | +39.4% | +98.0% | no | -1.0% |
| 2000-09-22 | -21.3% | over 20% | +2.18% | yes | -32.7% | -52.1% | -68.2% | yes | -55.7% |
| 2003-02-13 | -38.8% | over 20% | -3.38% | no | +17.6% | +27.6% | +53.4% | no | -2.4% |
| 2004-07-21 | -10.8% | 10-15% | +0.67% | no | +3.1% | +7.5% | +13.7% | no | -7.4% |
| 2005-04-29 | -12.7% | 10-15% | -0.12% | yes | +13.1% | +9.4% | +18.7% | no | +0.0% |
| 2006-06-15 | -10.5% | 10-15% | -0.08% | yes | +4.5% | +15.4% | +24.2% | no | -7.1% |
| 2008-02-01 | -17.1% | 15-20% | +0.33% | no | +8.0% | -1.3% | -33.5% | no | -8.5% |
| 2008-07-07 | -18.4% | 15-20% | -0.34% | no | -24.6% | -31.9% | -24.6% | yes | -44.6% |
| 2010-07-21 | -11.6% | 10-15% | +0.59% | no | +12.0% | +22.7% | +29.0% | no | -5.1% |
| 2011-08-17 | -10.2% | 10-15% | +0.85% | no | +12.1% | +24.7% | +34.1% | no | -1.7% |
| 2012-12-13 | -7.3% | 5-10% | +0.29% | no | +6.1% | +14.0% | +32.3% | no | -0.8% |
| 2015-09-30 | -10.7% | 10-15% | -0.01% | no | +9.5% | +7.6% | +16.3% | no | -5.8% |
| 2016-02-04 | -11.7% | 10-15% | -0.36% | no | +7.6% | +19.1% | +28.4% | no | -1.9% |
| 2016-06-28 | -9.1% | 5-10% | +0.30% | yes | +11.7% | +12.9% | +29.5% | no | +0.0% |
| 2018-12-03 | -7.8% | 5-10% | +0.14% | yes | +3.2% | +9.2% | +22.3% | yes | -13.2% |
| 2020-04-30 | -7.4% | 5-10% | +0.86% | no | +25.1% | +30.2% | +58.3% | no | +0.0% |
| 2022-03-02 | -14.1% | 10-15% | +0.48% | no | -8.1% | -12.5% | -12.3% | yes | -20.7% |
| 2025-04-14 | -15.2% | 15-20% | -0.09% | no | +22.6% | +31.4% | +41.6% | no | -5.4% |
| **2026-12-15 (live)** | **-17.6%** | 15-20% | **+0.57%** | yes | n/a | n/a | n/a | n/a | n/a |

Returns run from the close on the session after the cross. The 15-20% bucket includes 2008-02-01 and 2008-07-07, both inside the 2008 bear market.

## Live cross (P5, descriptive)

| Item | 15 Dec 2026 NDX cross |
|---|---|
| Drawdown at the cross (252-session high) | **-17.6%** (bucket 15-20%) |
| 200-day SMA, 20-session change | **+0.57%** (rising) |
| Hiking flag | **On**: FEDFUNDS 3.88% in Nov 2026 vs 3.63% in May 2026, a rise of exactly 25bp, the threshold |
| 50/200 gap on the cross day | -0.37%, the largest absolute gap on a cross day among the 26 NDX crosses (rank 1 of 26) |
| Entry | Close 16 Dec 2026, 26,252.68 |

**Three nearest analogues (n = 3, anecdote), on standardised drawdown, slope and hiking flag:**

| Cross | Drawdown | 200d slope | Hiking | 63d | 126d | 252d | Max further DD (126d) |
|---|---|---|---|---|---|---|---|
| 1994-05-13 | -12.8% | +0.31% | yes | +4.6% | +12.3% | +34.9% | -2.4% |
| 2005-04-29 | -12.7% | -0.12% | yes | +13.1% | +9.4% | +18.7% | 0.0% |
| 2006-06-15 | -10.5% | -0.08% | yes | +4.5% | +15.4% | +24.2% | -7.1% |

All three were shallower than today's drawdown, because no past hiking-cycle cross sat in the 15-20% bucket. This is three anecdotes, not a forecast.

## What is consensus and what is priced (beauty-contest)

- **Consensus is split:**
  - "buy signal" (published base rates);
  - "further downside" (the 2022 parallel, weak breadth).
- **Both camps cite the same numbers:** the cross arriving after a 15-18% drawdown.
- **On this evidence the cross shows no effect of its own, though a moderate one is not ruled out (power check).** So the debate is mostly about whether this drawdown is a correction or the start of a bear market.
- **Not checked here:** positioning, options pricing and breadth. That second-level question is left open.

## Re-checks (live cross, from the 16 Dec 2026 entry close)

| Horizon | Date (NYSE calendar) |
|---|---|
| 21 sessions | **2027-01-19** |
| 63 sessions | **2027-03-19** |
| 126 sessions | **2027-06-21** |

Dates are counted on the NYSE calendar with these holidays removed: 25 Dec 2026; 1 Jan, 18 Jan, 15 Feb, 26 Mar, 31 May, 18 Jun and 5 Jul 2027. Check them against the exchange's published calendar before use.

## Deviations and flags

- **D1** (dated in PREREG): the first event in each index (NDX 1986-09-19, Composite 1971-11-22) predates a full 252-session drawdown. It is left out of the matched comparisons, and kept in P1, P3 and P4.
- **Splice kill condition fired:** FRED and Yahoo differ by 1.41% on the 2003-02-13 cross, so NDX uses Yahoo `^NDX` for all dates.
- **Same events, different p-values:** P3 and P4 p-values differ slightly between W = 0 and W = 21 although the events are identical. That is because the permutation draws run in sequence from one seeded generator.
- **Skipped:** the regime-read skill was not used (optional). The Step 4 TradingView indicator was not built (optional); see the PR.

## Limitations

- **Low power:** a true one-year gap of 10 points would be flagged about 29% of the time (power check).
- **Price index, not total return.**
- **Overlapping windows:** the 252-session windows of pool days, and of crosses close together, overlap.
- **Clustering:** crosses cluster in 2000-02 and 2008, so the effective n is below 24.
- **Small n:** 24 matched events, and 8 in each small P3 and P4 group.
- **Drawdown matching only:** matching on drawdown bucket does not separate bear markets from corrections.
- **Second-hand claims:** all published claims come from X posts and were not verified at source.
- **Data route:** FRED series were read through the FRED API (Firecrawl), because direct downloads failed from this session.
