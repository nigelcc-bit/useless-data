# Findings: useless-data

Last updated: 2026-12-25

Nothing here is a trading recommendation.

One section per study; re-running a study replaces its section, never adds a
second one. Every finding uses the schema in [README.md](README.md#findings).
`hypothesis` is the statement that was tested and `verdict` refers to it;
`finding` and `key_stats` are the plain-English result. Every string under
`numbers` is copied verbatim from `source_file`, every number spoken in
`finding` or `key_stats` appears in `numbers`, and `scripts/check_findings.py`
enforces both.

## quick-lookups/2026-11-25-mu-regime-read

Status: complete | Run: 2026-11-25 | Source: quick-lookups/2026-11-25-mu-regime-read/RESULT.md

```yaml
- id: ud-mu-regime-read-regime-change
  study: quick-lookups/2026-11-25-mu-regime-read
  type: quant
  region: US
  topic: equities
  hypothesis: Micron's 2026 selloff is a lasting regime change rather than a short flush.
  verdict: weak
  finding: Micron entered a jumpy, high-volatility phase in August 2025, during its rally. The 2026 selloff itself has so far lasted no longer than a normal shakeout.
  key_stats:
    - "high-volatility phase 326 trading days old"
    - "selloff phase 18 trading days old, past spells usually under 56"
  confidence: 60
  numbers:
    - "VERDICT: WEAK | confidence 60%"
    - "**326** (since 2025-08-11)"
    - "the June 2026 peak"
    - "only **18 sessions**, below the past p75 of 56"
  source_file: quick-lookups/2026-11-25-mu-regime-read/RESULT.md
  run_date: 2026-11-25
  valid_until: 2027-02-15
  owner: fx-115
  links_to: []
  people: []
```

## studies/2026-11-flush-or-regime

Status: complete | Run: 2026-12-25 | Source: RESULTS.md

```yaml
- id: ud-flush-or-regime-h4-driver-rotation
  study: studies/2026-11-flush-or-regime
  type: quant
  region: US
  topic: ai-supply-chain
  hypothesis: What drove AI-stock returns changed between the October and November 2026 selloffs.
  verdict: inconclusive
  finding: Unproven, not disproved. The earlier "supported" verdict rested on a faulty test; the corrected one does not reject, and it would often miss a real change.
  key_stats:
    - "corrected p-value 0.17, was below 0.001"
    - "a real change of this size would be found about 35% of the time"
    - "0 of 11 planned tests pass the many-tests check"
  confidence: null
  numbers:
    - "| p | &lt;0.001 (0 of 999) | **0.17** (1,721 of 9,999) |"
    - "only about **35%** of the time"
    - "| Pre-registered | (see csv) | 11 | **0** (v1: 1, `H4_WALD_E6_E7`; now BH p=0.63) |"
    - "funding Shapley E6=0.011"
  source_file: studies/2026-11-flush-or-regime/RESULTS.md
  run_date: 2026-12-24
  valid_until: null
  owner: fx-115
  links_to: [ud-flush-or-regime-h3-crowding]
  people: []
- id: ud-flush-or-regime-h2-seesaw
  study: studies/2026-11-flush-or-regime
  type: quant
  region: US
  topic: ai-supply-chain
  hypothesis: After a sharp split between AI chip suppliers and big-tech buyers, the gap snaps back, so extremes predict a rebound.
  verdict: inconclusive
  finding: Changed from killed. Nine past cases are too few to tell. After sharp splits the gap might snap back by a useful amount, or not at all.
  key_stats:
    - "average 63-day return +3.5% net, 90% range -5.5% to +12.6%"
    - "a 3% effect would be found 25% of the time"
    - "only 9 usable past cases"
  confidence: null
  numbers:
    - "+3.5% on average (9 cases, 7 positive)"
    - "| 90% range | **-5.5% to +12.6%** |"
    - "| Chance of finding a 3% effect | **25%** |"
    - "| Net 63-day return after a sharp split |"
  source_file: studies/2026-11-flush-or-regime/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-flush-or-regime-h5-trough-signal]
  people: []
- id: ud-flush-or-regime-h3-crowding
  study: studies/2026-11-flush-or-regime
  type: quant
  region: US
  topic: ai-supply-chain
  hypothesis: Crowded positioning, more than valuation, explains which AI stocks fall most in a selloff.
  verdict: inconclusive
  finding: Changed from killed. The study's own kill rule was not triggered, and each selloff has too few stocks to settle whether crowding matters.
  key_stats:
    - "valuation beat crowding in 3 of 6 selloffs; the kill rule needed 4"
    - "a 5-point crowding effect would be found 32% to 70% of the time"
    - "pooled test, added afterwards, shows nothing: p-value 0.85"
  confidence: null
  numbers:
    - "It needed valuation to beat crowding in 4 of 7 selloffs. Valuation won 3 of the 6 counted."
    - "5 more points of the differences between stocks explained"
    - "chance of finding it 32% to 70% in any one selloff"
    - "shows nothing (p 0.85)"
  source_file: studies/2026-11-flush-or-regime/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-flush-or-regime-h4-driver-rotation]
  people: []
- id: ud-flush-or-regime-h1-semis-further-drop
  study: studies/2026-11-flush-or-regime
  type: quant
  region: US
  topic: ai-supply-chain
  hypothesis: After a deep drawdown, chip stocks are more likely than the broad US market to fall another 10%.
  verdict: inconclusive
  finding: Chip stocks fell another 10% more often than the broad market after deep drawdowns, but with only 15 cases the gap could be chance.
  key_stats:
    - "chips fell another 10% in 40% of cases, the broad market in 24%"
    - "p-value 0.465, far from significant"
  confidence: null
  numbers:
    - "Further-10% DD within 63 sessions"
    - "H1b SOX 40% vs SPX 24%, Fisher p=0.465 (BH 0.73)"
    - "SOX 10 / 15"
  source_file: studies/2026-11-flush-or-regime/RESULTS.md
  run_date: 2026-11-12
  valid_until: null
  owner: fx-115
  links_to: [ud-testing-nasdaq-bear-trap-reclaim-returns]
  people: []
- id: ud-flush-or-regime-h5-trough-signal
  study: studies/2026-11-flush-or-regime
  type: quant
  region: US
  topic: ai-supply-chain
  hypothesis: A signal taken after chip suppliers hit a low against big-tech buyers predicts their performance over the next three months.
  verdict: prior-only
  finding: This signal could not be tested yet. There were only 4 out-of-sample cases, below the 8 needed.
  key_stats:
    - "4 usable test cases, 8 required"
  confidence: null
  numbers:
    - "Troughs=15; train=10 / OOS=5; OOS L10 N=4"
    - "N ≥ 8"
  source_file: studies/2026-11-flush-or-regime/RESULTS.md
  run_date: 2026-11-12
  valid_until: null
  owner: fx-115
  links_to: [ud-flush-or-regime-h2-seesaw]
  people: []
- id: ud-flush-or-regime-supplier-drop-corrected
  study: studies/2026-11-flush-or-regime
  type: quant
  region: US
  topic: ai-supply-chain
  hypothesis: AI suppliers fell 12.9% on 5 November 2026, as an earlier note said.
  verdict: killed
  finding: Rebuilt from raw prices, AI suppliers fell 13.53% on 5 November, not 12.9%. The earlier note had put some companies in the wrong group.
  key_stats:
    - "supplier average fell 13.53%, not 12.9%"
  confidence: null
  numbers:
    - "Supplier EW 5 Nov"
    - "−13.53%"
    - "note −12.9 **SUPERSEDED** (neocloud layer error)"
  source_file: studies/2026-11-flush-or-regime/RESULTS.md
  run_date: 2026-11-12
  valid_until: null
  owner: fx-115
  links_to: []
  people: []
```

## studies/11-2026-fed-path-vs-term-premium

Status: complete | Run: 2026-12-25 | Source: RESULTS.md

```yaml
- id: ud-fed-path-vs-term-premium-h1-path-driven
  study: studies/11-2026-fed-path-vs-term-premium
  type: quant
  region: US
  topic: rates
  hypothesis: The extra pay investors demand for holding long bonds, the term premium, accounts for more than half of the 2026 rise in the 10-year Treasury yield.
  verdict: inconclusive
  finding: Changed from killed. Both models put the term premium under half of the rise, one by only 3.1 basis points, and the models disagree by far more.
  key_stats:
    - "main model: -3% of the rise, second model: 46.5%"
    - "second model misses half by 3.1 basis points, the models differ by 44"
  confidence: null
  numbers:
    - "| ACM (main) | +86.6bp | -2.4bp | **-3%** | 45.7bp |"
    - "| Kim-Wright (second) | +89.3bp | +41.5bp | **46.5%** | **3.1bp** |"
    - "But they differ by **44bp**"
  source_file: studies/11-2026-fed-path-vs-term-premium/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-fed-path-vs-term-premium-tp-level]
  people: []
- id: ud-fed-path-vs-term-premium-h2-hike-cycles
  study: studies/11-2026-fed-path-vs-term-premium
  type: quant
  region: US
  topic: rates
  hypothesis: The term premium's share of the yield rise in the 2026 hiking window is higher than in each of the six earlier hiking cycles.
  verdict: prior-only
  finding: The term premium's share of the 2026 rise was lower, not higher, than in earlier hiking cycles, but six past cycles are too few to test.
  key_stats:
    - "term premium share 0.10 in the main model, 0.46 in the second"
    - "6 past cycles, 8 needed for a test"
  confidence: null
  numbers:
    - "Prior only (N = 6 < 8)"
    - "2026 window TP share: ACM **0.10**, KW **0.46**"
  source_file: studies/11-2026-fed-path-vs-term-premium/RESULTS.md
  run_date: 2026-11-19
  valid_until: null
  owner: fx-115
  links_to: [ud-fed-path-vs-term-premium-h1-path-driven]
  people: []
- id: ud-fed-path-vs-term-premium-h3-no-decoupling
  study: studies/11-2026-fed-path-vs-term-premium
  type: quant
  region: US
  topic: rates
  hypothesis: The 10-year yield broke away from the 2-year yield in 2026.
  verdict: killed
  finding: The ten-year and two-year yields moved together about as closely as in a normal year.
  key_stats:
    - "R-squared 0.668, typical for a year"
    - "ranked 21st of 36 years for how closely they moved"
  confidence: null
  numbers:
    - "R² 2026 = **0.668** (β 0.73)"
    - "21 of 36 base years have R² ≤ 2026"
  source_file: studies/11-2026-fed-path-vs-term-premium/RESULTS.md
  run_date: 2026-11-19
  valid_until: null
  owner: fx-115
  links_to: []
  people: []
- id: ud-fed-path-vs-term-premium-h4-oil
  study: studies/11-2026-fed-path-vs-term-premium
  type: quant
  region: US
  topic: rates
  hypothesis: Oil prices drove the term premium in 2026.
  verdict: inconclusive
  finding: Changed from killed. The two models disagree. The main one cannot rule out a useful oil effect, and the second finds one. The link is unproven.
  key_stats:
    - "main model slope 16.4, 90% range -2.0 to +34.9"
    - "second model slope 21.7, 90% range 10.6 to 32.8"
    - "an effect of 20 would be found 56% of the time in the main model"
  confidence: null
  numbers:
    - "| Oil, H4a | ACM (main) | 16.4 | **-2.0 to +34.9** | 20bp per unit of log oil"
    - "| Oil, H4a | Kim-Wright (second) | 21.7 | **10.6 to 32.8** |"
    - "| Test | Model | Slope | 90% range |"
    - "chance of finding it 56% main model"
  source_file: studies/11-2026-fed-path-vs-term-premium/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: []
  people: []
- id: ud-fed-path-vs-term-premium-h5-fed-days
  study: studies/11-2026-fed-path-vs-term-premium
  type: quant
  region: US
  topic: rates
  hypothesis: On Fed decision days, the term premium responds to policy news in the 2-year yield.
  verdict: inconclusive
  finding: Changed from killed. On Fed decision days the main model shows almost no term premium response, and a second model shows a clear one.
  key_stats:
    - "main model slope 0.04, 90% range -0.10 to +0.19"
    - "second model slope 0.33, 90% range 0.28 to 0.37"
  confidence: null
  numbers:
    - "| Fed days, H5a | ACM (main) | 0.04 | **-0.10 to +0.19** |"
    - "| Fed days, H5a | Kim-Wright (second) | 0.33 | **0.28 to 0.37** |"
    - "| Test | Model | Slope | 90% range |"
  source_file: studies/11-2026-fed-path-vs-term-premium/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: []
  people: []
- id: ud-fed-path-vs-term-premium-tp-level
  study: studies/11-2026-fed-path-vs-term-premium
  type: quant
  region: US
  topic: rates
  hypothesis: The term premium in November 2026 is unusually high by historical standards.
  verdict: weak
  finding: The term premium is high compared with the years since 2008 but middling since 1990, and it was already that high at the end of 2025.
  key_stats:
    - "96th percentile since 2015 in the main model"
    - "43rd percentile since 1990"
  confidence: null
  numbers:
    - "high for the post-2008 era (96th percentile since 2015 under ACM, 99th under KW) but middling over 1990-2026 (43rd, 62nd); under ACM it was already that high on 31 Dec 2025"
  source_file: studies/11-2026-fed-path-vs-term-premium/README.md
  run_date: 2026-11-19
  valid_until: null
  owner: fx-115
  links_to: [ud-fed-path-vs-term-premium-h1-path-driven]
  people: []
```

## studies/11-2026-bandwidth-false-discovery

Status: complete | Run: 2026-11-17 | Source: README.md

```yaml
- id: ud-bandwidth-false-discovery-h1-noise-edges
  study: studies/11-2026-bandwidth-false-discovery
  type: quant
  region: US
  topic: methods
  hypothesis: Looking at stock data in finer detail makes a pattern-finder find more fake winning patterns in pure noise.
  verdict: supported
  finding: Finer detail made the pattern-finder find fake winning patterns in pure noise far more often, and the real data never beat the noise.
  key_stats:
    - "fake hits rose from 0.2-0.6% to 4.8-6.4% of tries"
    - "best real score 2.86, under the bar of 3"
  confidence: null
  numbers:
    - "rises from 0.2-0.6% at 4x to 4.8-6.4% at 0.25x"
    - "The real data never cleared t > 3 (max 2.86, at 0.25x, placebo p 0.10)"
  source_file: studies/11-2026-bandwidth-false-discovery/README.md
  run_date: 2026-11-17
  valid_until: null
  owner: fx-117
  links_to: [ud-testing-nasdaq-bear-trap-reclaim-returns]
  people: []
- id: ud-bandwidth-false-discovery-h2-net-losses
  study: studies/11-2026-bandwidth-false-discovery
  type: quant
  region: US
  topic: methods
  hypothesis: The pattern strategy made money after trading costs from 2005 to 2025.
  verdict: killed
  finding: After trading costs, every version of the strategy lost money from 2005 to 2025, mostly because it traded too often.
  key_stats:
    - "lost 3% to 9% a year after costs"
    - "trading costs about 10% a year"
  confidence: null
  numbers:
    - "Walk-forward 2005-2025, net of 10bp per side, nothing survives"
    - "All 28 cells lose money: -3% to -9% a year, net t -1.0 to -7.2"
    - "Turnover of about 0.40 a day costs about 10% a year"
  source_file: studies/11-2026-bandwidth-false-discovery/README.md
  run_date: 2026-11-17
  valid_until: null
  owner: fx-117
  links_to: [ud-bandwidth-false-discovery-gross-signal]
  people: []
- id: ud-bandwidth-false-discovery-gross-signal
  study: studies/11-2026-bandwidth-false-discovery
  type: quant
  region: US
  topic: methods
  hypothesis: Before trading costs, the pattern carries a real predictive signal.
  verdict: weak
  finding: Before costs there was a small signal, mostly rebounds after big overnight drops and stronger with smoother settings, but never strong enough to convince.
  key_stats:
    - "12 of 28 versions beat nearly all random comparisons"
    - "best test score 2.9, under the bar of 3"
  confidence: null
  numbers:
    - "Gross t is 0.4-2.9 (none above 3)"
    - "12 of 28 cells beat all or nearly all of 50 placebos"
    - "Spearman 0.63"
  source_file: studies/11-2026-bandwidth-false-discovery/README.md
  run_date: 2026-11-17
  valid_until: null
  owner: fx-117
  links_to: [ud-bandwidth-false-discovery-h1-noise-edges]
  people: []
- id: ud-bandwidth-false-discovery-holdout-2026
  study: studies/11-2026-bandwidth-false-discovery
  type: quant
  region: US
  topic: methods
  hypothesis: The pattern strategy works on unseen 2026 data.
  verdict: inconclusive
  finding: On unseen 2026 data every version made money, but it was really one bet on rebounds in a good year and not statistically significant.
  key_stats:
    - "made 7% to 40% a year after costs"
    - "219 trading days, 12 distinct bets"
  confidence: null
  numbers:
    - "2 Jan to 13 Nov 2026, 219 trading days"
    - "Net returns were positive in every cell (+7% to +40% annualised, net t 0.30-1.95)"
    - "The 28 cells use only 12 distinct pockets"
  source_file: studies/11-2026-bandwidth-false-discovery/README.md
  run_date: 2026-11-17
  valid_until: null
  owner: fx-117
  links_to: [ud-bandwidth-false-discovery-gross-signal]
  people: []
```

## studies/2026-11-testing-nasdaq-bear-trap

Status: interim | Run: 2026-12-25 | Source: RESULTS.md

```yaml
- id: ud-testing-nasdaq-bear-trap-reclaim-returns
  study: studies/2026-11-testing-nasdaq-bear-trap
  type: quant
  region: US
  topic: equities
  hypothesis: When the S&P 500 climbs back above a broken low, returns afterwards beat those after similar drops.
  verdict: killed
  finding: Still killed, now for the S&P 500 only. Edges of 2, 3 and 5 points at 20, 60 and 120 days are ruled out; smaller ones are not.
  key_stats:
    - "S&P 120-day return +3.7% vs +3.6%, p 0.46"
    - "120-day gap likely between -2.9 and +3.2 points"
    - "edges this size would be found 82%, 82% and 85% of the time"
  confidence: null
  numbers:
    - "S&P 120-day return: +3.7% against +3.6% (p = 0.46)"
    - "| S&P 500 | 120 | +0.1 | **-2.9 to +3.2** | 5 points | **85%** |"
    - "edges of 2, 3 and 5 points at 20, 60 and 120 days are ruled out"
    - "chance of finding it 82%, 82% and 85%"
  source_file: studies/2026-11-testing-nasdaq-bear-trap/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-bandwidth-false-discovery-h1-noise-edges, ud-flush-or-regime-h1-semis-further-drop, ud-testing-nasdaq-bear-trap-reclaim-nasdaq]
  people: []
- id: ud-testing-nasdaq-bear-trap-reclaim-nasdaq
  study: studies/2026-11-testing-nasdaq-bear-trap
  type: quant
  region: US
  topic: equities
  hypothesis: When the Nasdaq climbs back above a broken low, returns afterwards beat those after similar drops.
  verdict: inconclusive
  finding: Changed from killed, for the Nasdaq only. With 36 cases the test could only find an edge of about 11 points at 120 days.
  key_stats:
    - "Nasdaq 120-day return +11.6% vs +10.0%, p 0.32"
    - "120-day gap likely between -5.9 and +9.0 points"
    - "a 5-point edge at 120 days would be found 30% of the time"
  confidence: null
  numbers:
    - "Nasdaq 120-day return: +11.6%, against +10.0% for all days 5-20% below their high (p = 0.32)"
    - "| Nasdaq | 120 | +1.6 | **-5.9 to +9.0** | 5 points | **30%** | **11.2** | No |"
    - "36 cases could only find an edge of about 11 points at 120 days"
  source_file: studies/2026-11-testing-nasdaq-bear-trap/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-testing-nasdaq-bear-trap-reclaim-returns]
  people: []
- id: ud-testing-nasdaq-bear-trap-reclaim-rate
  study: studies/2026-11-testing-nasdaq-bear-trap
  type: quant
  region: US
  topic: equities
  hypothesis: Broken lows in the Nasdaq and S&P 500 are usually reclaimed within 10 days.
  verdict: prior-only
  finding: A base rate, no longer "supported". Broken lows are usually reclaimed within 10 days, but fake price paths with no support levels do it almost as often.
  key_stats:
    - "Nasdaq 86%, fake paths 79%, p 0.283"
    - "S&P 78%, fake paths 75%, p 0.487"
  confidence: null
  numbers:
    - "Nasdaq 100: 86% of breaks (37 of 43) were reclaimed within 10 trading days"
    - "86% observed, 79% on simulated paths (p 0.283)"
    - "78% observed, 75% on simulated paths (p 0.487)"
  source_file: studies/2026-11-testing-nasdaq-bear-trap/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-testing-nasdaq-bear-trap-retest-rate]
  people: []
- id: ud-testing-nasdaq-bear-trap-retest-rate
  study: studies/2026-11-testing-nasdaq-bear-trap
  type: quant
  region: US
  topic: equities
  hypothesis: After a reclaim, prices usually fall back to test the old low within 60 days.
  verdict: prior-only
  finding: A base rate, no longer "supported". Retests within 60 days match chance for the Nasdaq. The S&P is above chance on the main test, but that is fragile.
  key_stats:
    - "Nasdaq 72%, fake paths 65%, p 0.399"
    - "S&P 79%, fake paths 64%, p 0.004"
    - "S&P p-value rises to 0.140 on another way of building fake paths"
  confidence: null
  numbers:
    - "Nasdaq 72%; S&P 79% within 60 days"
    - "72% observed, 65% on simulated paths (p 0.399)"
    - "79% observed, 64% on simulated paths (p 0.004)"
    - "p runs from 0.004 (block) to 0.140 (gbm)"
  source_file: studies/2026-11-testing-nasdaq-bear-trap/RESULTS.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-testing-nasdaq-bear-trap-reclaim-rate]
  people: []
- id: ud-testing-nasdaq-bear-trap-live-2026
  study: studies/2026-11-testing-nasdaq-bear-trap
  type: quant
  region: US
  topic: equities
  hypothesis: After its 9 November 2026 reclaim, the Nasdaq 100 follows the usual pattern of a retest within 60 days.
  verdict: interim
  finding: The live case retested the sweep low and fell a further 10.3%. Whether it hits a 20% drawdown or regains its high stays open until 2027-05-04.
  key_stats:
    - "first close below 26,629.81 on 2026-11-19"
    - "lowest close 25,028.98, above the 24,979.58 threshold"
  confidence: null
  numbers:
    - "Lowest close 25,028.98 is -10.3% from the 27,907.63 reclaim close"
    - "First close below the 26,629.81 sweep low on 2026-11-19 (26,517.05); lowest close 25,028.98 on 2026-11-20"
    - "a close at or below 0.8 x H (24,979.58) within 120 days"
    - "valid_until: 2027-05-04 (120 trading days after the reclaim)"
  source_file: studies/2026-11-testing-nasdaq-bear-trap/RESULTS.md
  run_date: 2026-12-01
  valid_until: 2027-05-04
  owner: fx-115
  links_to: [ud-testing-nasdaq-bear-trap-retest-rate]
  people: []
```

## quick-lookups/2026-11-26-thanksgiving-week-drawdown

Status: interim | Run: 2026-12-25 | Source: quick-lookups/2026-11-26-thanksgiving-week-drawdown/RESULT.md

```yaml
- id: ud-thanksgiving-week-drawdown-c1-seasonal
  study: quick-lookups/2026-11-26-thanksgiving-week-drawdown
  type: quant
  region: US
  topic: equities
  hypothesis: The S&P 500 rises more often in Thanksgiving week than in other four-day stretches.
  verdict: weak
  finding: Thanksgiving week rose in most years, more often than ordinary weeks, but the main test narrowly missed the bar once many tests were accounted for.
  key_stats:
    - "up in 53 of 76 years, versus 56.6% for other weeks"
    - "adjusted p-value 0.053, just above 0.05"
  confidence: 60
  numbers:
    - "week up in **53 of 76 years (69.7%)** vs 56.6% for other 4-day windows; raw p 0.022, BH p 0.053"
    - "the week up-rate's BH p drops below 0.05"
  source_file: quick-lookups/2026-11-26-thanksgiving-week-drawdown/RESULT.md
  run_date: 2026-11-26
  valid_until: 2027-01-04
  owner: fx-115
  links_to: [ud-thanksgiving-week-drawdown-c2-decay]
  people: []
- id: ud-thanksgiving-week-drawdown-c2-decay
  study: quick-lookups/2026-11-26-thanksgiving-week-drawdown
  type: quant
  region: US
  topic: equities
  hypothesis: The Thanksgiving-week edge has faded since 1988.
  verdict: inconclusive
  finding: Changed from killed. Thanksgiving week rose less often after 1988, and the sample is too small to tell no fade from a complete one.
  key_stats:
    - "up 73.7% of years in 1950-1987, 65.8% in 1988-2025"
    - "drop likely between -9.4 and +25.2 points; a complete fade is 17.1"
    - "a complete fade would be found 27% of the time"
  confidence: null
  numbers:
    - "hit rate **73.7% (1950-1987) vs 65.8% (1988-2025)**, Fisher p 0.618"
    - "**90% range: -9.4 to +25.2 points**"
    - "the whole edge, **17.1 points**"
    - "**Chance of finding a complete fade:** **27%**"
  source_file: quick-lookups/2026-11-26-thanksgiving-week-drawdown/RESULT.md
  run_date: 2026-12-25
  valid_until: 2027-01-04
  owner: fx-115
  links_to: [ud-thanksgiving-week-drawdown-c1-seasonal]
  people: []
- id: ud-thanksgiving-week-drawdown-c3-drawdown
  study: quick-lookups/2026-11-26-thanksgiving-week-drawdown
  type: quant
  region: US
  topic: equities
  hypothesis: When the S&P 500 enters Thanksgiving week down 10-20% from its high, it is less likely to finish the year above its Black Friday close.
  verdict: inconclusive
  finding: In past corrections the market finished the year above Black Friday less often, but with 15 cases the gap may be chance.
  key_stats:
    - "year-end up in 6 of 15 correction years, 43 of 60 other years"
    - "likely range 22.7% to 60.9%"
  confidence: 55
  numbers:
    - "year-end up in **6 of 15 correction years (40.0%)** vs 43 of 60 other years (71.7%); 90% interval 22.7% to 60.9% spans 50%"
  source_file: quick-lookups/2026-11-26-thanksgiving-week-drawdown/RESULT.md
  run_date: 2026-11-26
  valid_until: 2027-01-04
  owner: fx-115
  links_to: [ud-flush-or-regime-h1-semis-further-drop]
  people: []
- id: ud-thanksgiving-week-drawdown-c4-liquidity
  study: quick-lookups/2026-11-26-thanksgiving-week-drawdown
  type: quant
  region: US
  topic: equities
  hypothesis: The S&P 500 moves less on Black Friday than on a normal trading day.
  verdict: weak
  finding: Black Friday moves were about as large as on a normal day; earlier and later decades pointed opposite ways.
  key_stats:
    - "typical Black Friday move 0.92 times a normal day"
    - "p-value 0.880"
  confidence: 50
  numbers:
    - "median absolute move **0.92x** a normal day, Mann-Whitney p 0.880; halves disagree"
  source_file: quick-lookups/2026-11-26-thanksgiving-week-drawdown/RESULT.md
  run_date: 2026-11-26
  valid_until: 2027-01-04
  owner: fx-115
  links_to: []
  people: []
```

## quick-lookups/2026-11-27-token-pricing

Status: complete | Run: 2026-12-25 | Source: quick-lookups/2026-11-27-token-pricing/RESULT.md

```yaml
- id: ud-token-pricing-crack
  study: quick-lookups/2026-11-27-token-pricing
  type: quant
  region: US
  topic: ai-pricing
  hypothesis: Falling AI token prices are a crack in the AI revenue thesis, with business spending not keeping up as prices fall.
  verdict: inconclusive
  finding: Changed from killed. One of the three tests was met largely by construction, so the result settles little. A corrected forward test starts 10 January 2027.
  key_stats:
    - "token prices down 43% and spend up 20% over the latest 13 weeks"
    - "price-sensitivity reading 1.33; a crack needs below 1"
  confidence: null
  numbers:
    - "price -43%, volume +108%, spend +20%"
    - "latest 13 weeks"
    - "(combined |e| 1.33)"
    - "The forward test, due from 10 Jan 2027"
    - "needs combined |e| < 1 for 8 consecutive weeks"
  source_file: quick-lookups/2026-11-27-token-pricing/RESULT.md
  run_date: 2026-12-25
  valid_until: 2027-01-10
  owner: fx-115
  links_to: [ud-token-pricing-anthropic-elasticity, ud-token-pricing-mix, ud-token-pricing-revenue-per-compute]
  people: []
- id: ud-token-pricing-anthropic-elasticity
  study: quick-lookups/2026-11-27-token-pricing
  type: quant
  region: US
  topic: ai-pricing
  hypothesis: Spending on Anthropic's models still rises faster than its token prices fall.
  verdict: weak
  finding: Only just, since Anthropic's spend grew 5.9% over 13 weeks while its prices fell, and that margin has shrunk every week for two months.
  key_stats:
    - "Anthropic token spend up 5.9% over 13 weeks"
    - "Anthropic price-sensitivity reading of 1.10, close to the tipping point"
  confidence: null
  numbers:
    - "13-week spend growth **+5.9%**"
    - "1.10"
  source_file: quick-lookups/2026-11-27-token-pricing/RESULT.md
  run_date: 2026-11-27
  valid_until: 2027-01-10
  owner: fx-115
  links_to: [ud-token-pricing-crack]
  people: []
- id: ud-token-pricing-mix
  study: quick-lookups/2026-11-27-token-pricing
  type: quant
  region: US
  topic: ai-pricing
  hypothesis: Average token prices fell mostly because customers switched to cheaper models, not because prices were cut.
  verdict: weak
  finding: It depends on definitions, since the same model versions did not get cheaper, but newer versions in each tier cost far less, so tier for tier prices fell 65%.
  key_stats:
    - "same-version prices up 2% since the March peak"
    - "tier-for-tier prices down 65% since the March peak"
  confidence: null
  numbers:
    - "Like-for-like **+2%**"
    - "Like-for-like **-65%**"
  source_file: quick-lookups/2026-11-27-token-pricing/RESULT.md
  run_date: 2026-11-27
  valid_until: null
  owner: fx-115
  links_to: [ud-token-pricing-crack]
  people: []
- id: ud-token-pricing-share-vs-price
  study: quick-lookups/2026-11-27-token-pricing
  type: quant
  region: US
  topic: ai-pricing
  hypothesis: Anthropic's share of business AI token spend does not respond to its price relative to OpenAI.
  verdict: prior-only
  finding: Too little data to test, since Anthropic's share tends to slip when it gets relatively pricier, but the sample equals about 5.8 independent points.
  key_stats:
    - "effective sample of only 5.8 independent data points"
  confidence: null
  numbers:
    - "effective n = 5.8"
  source_file: quick-lookups/2026-11-27-token-pricing/RESULT.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: []
  people: []
- id: ud-token-pricing-revenue-per-compute
  study: quick-lookups/2026-11-27-token-pricing
  type: quant
  region: US
  topic: ai-pricing
  hypothesis: Anthropic's revenue per dollar of compute is falling.
  verdict: prior-only
  finding: Changed from killed. Only 7 quarters exist, and the answer depends on the starting one. Up against early 2026, down 17% against the quarter before.
  key_stats:
    - "revenue per compute dollar of 1.40 in Q1 2026, 2.08 in Q2 and 1.72 in Q3"
    - "7 quarters of data, 8 needed for a test"
  confidence: null
  numbers:
    - "**1.40** (Q1 2026), **2.08** (Q2), **1.72** (Q3)"
    - "revenue per compute dollar fell **17%**, from **2.08** to **1.72**"
    - "There are **7 quarters** of data, below the 8 that protocol rule 6 needs"
  source_file: quick-lookups/2026-11-27-token-pricing/RESULT.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-token-pricing-crack]
  people: []
```

## quick-lookups/2026-12-14-oracle-funding-grade

Status: complete | Run: 2026-12-15 | Source: quick-lookups/2026-12-14-oracle-funding-grade/RESULT.md

```yaml
- id: ud-oracle-funding-grade-p1-funding-sign
  study: quick-lookups/2026-12-14-oracle-funding-grade
  type: quant
  region: US
  topic: equities
  hypothesis: On Oracle's December 2026 earnings, the next-day stock-specific return moved in the direction of the funding numbers.
  verdict: killed
  finding: No, for this one event. Every funding number came in worse than the bar, yet Oracle rose 11.02% more than the market and software stocks implied.
  key_stats:
    - "funding score -3 on a scale of -3 to +3"
    - "stock-specific return +11.02%, 3.95 times a normal day's noise"
  confidence: null
  numbers:
    - "Funding score -3 (alt. reading -1) | abnormal return +11.02%, z = +3.95 -> signs differ"
    - "| **Funding score** | -3 to +3 |"
  source_file: quick-lookups/2026-12-14-oracle-funding-grade/RESULT.md
  run_date: 2026-12-15
  valid_until: null
  owner: fx-115
  links_to: [ud-oracle-funding-grade-p2-eps-vs-funding]
  people: []
- id: ud-oracle-funding-grade-p2-eps-vs-funding
  study: quick-lookups/2026-12-14-oracle-funding-grade
  type: quant
  region: US
  topic: equities
  hypothesis: When Oracle's earnings beat but its funding numbers disappointed, the stock followed the funding numbers rather than earnings.
  verdict: killed
  finding: No, for this one event. Earnings per share beat and the stock rose sharply, following earnings rather than the weak funding numbers.
  key_stats:
    - "earnings per share 2.04 against a 1.89 bar"
    - "raw one-day gain 9.86%"
  confidence: null
  numbers:
    - "| EPS (non-GAAP diluted) | BEAT >= 1.93; MISS <= 1.85 (bar 1.89) | 2.04 |"
    - "| ORCL raw | **+9.86%** (98.60 to 108.32) |"
  source_file: quick-lookups/2026-12-14-oracle-funding-grade/RESULT.md
  run_date: 2026-12-15
  valid_until: null
  owner: fx-115
  links_to: [ud-oracle-funding-grade-p1-funding-sign]
  people: []
```

## studies/11-2026-growth-value-derating

Status: complete | Run: 2026-12-25 | Source: studies/11-2026-growth-value-derating/RESULTS.md

```yaml
- id: ud-growth-value-derating-earnings-driven
  study: studies/11-2026-growth-value-derating
  type: quant
  region: US
  topic: equities
  hypothesis: The 2026 fall in the S&P 500 Growth forward P/E was driven by rising forward earnings rather than falling prices.
  verdict: supported
  finding: Yes, rising forecasts explain 95.5% of the fall from the October 2025 peak. Measured from August 2026, the fall is about half price.
  key_stats:
    - "rising earnings explain 95.5% of the P/E drop"
    - "P/E down from 29.32 to 17.10 between 31 Oct 2025 and 27 Nov 2026"
    - "4 of 86 start weeks with a 20-point log fall are not earnings-driven"
  confidence: null
  numbers:
    - "account for **95.5%** of the Growth P/E drop from **29.32x** (31 Oct 2025) to **17.10x** (27 Nov 2026)"
    - "of the 86 start weeks with a fall of at least 20 log points, 82 are earnings-driven"
    - "The other **4 of 86** are the four weeks of August 2026, where the fall is about half price"
  source_file: studies/11-2026-growth-value-derating/RESULTS.md
  run_date: 2026-12-25
  valid_until: 2027-01-08
  owner: fx-115
  links_to: [ud-growth-value-derating-reshuffle-artefact, ud-growth-value-derating-crossing, ud-growth-value-derating-inflated-estimates]
  people: []
- id: ud-growth-value-derating-reshuffle-artefact
  study: studies/11-2026-growth-value-derating
  type: quant
  region: US
  topic: equities
  hypothesis: The December 2025 index reshuffle is a material cause of the Growth P/E drop.
  verdict: killed
  finding: No, the reshuffle accounts for only 5.7% of the drop, and no alternative window or start date pushes it near the 30% bar.
  key_stats:
    - "reshuffle share 5.7% of the drop, 10.1% at most across variants"
  confidence: null
  numbers:
    - "COMPOSITION **5.7%**; 5.1% to 10.1% across variants"
    - "COMPOSITION > 30%"
  source_file: studies/11-2026-growth-value-derating/RESULTS.md
  run_date: 2026-11-28
  valid_until: 2027-01-08
  owner: fx-115
  links_to: [ud-growth-value-derating-earnings-driven]
  people: []
- id: ud-growth-value-derating-crossing
  study: studies/11-2026-growth-value-derating
  type: quant
  region: US
  topic: equities
  hypothesis: Growth fell below Value on P/E mainly because Growth earnings estimates rose faster, not because Growth prices fell.
  verdict: supported
  finding: Mostly. From 31 October 2025, faster Growth earnings explain 66% of the gap that closed and stronger Value prices 23%. The shares depend heavily on the start date.
  key_stats:
    - "faster Growth earnings growth explains 66% of the gap"
    - "Value's stronger prices explain 23% of the gap"
    - "the 66% runs from 23% to 116% across start weeks"
  confidence: null
  numbers:
    - "**66%** from faster Growth EPS growth"
    - "**23%** from Value's price outperforming"
    - "the 66% is for the 31 Oct 2025 start"
    - "runs from **23% to 116%**"
  source_file: studies/11-2026-growth-value-derating/RESULTS.md
  run_date: 2026-12-25
  valid_until: 2027-01-08
  owner: fx-115
  links_to: [ud-growth-value-derating-earnings-driven]
  people: []
- id: ud-growth-value-derating-inflated-estimates
  study: studies/11-2026-growth-value-derating
  type: quant
  region: US
  topic: equities
  hypothesis: The earnings behind the Growth de-rating are inflated, with the biggest Growth companies' cash flow not keeping up with their reported profits.
  verdict: inconclusive
  finding: Inconclusive, was "supported". Cash fell behind profits and the pre-set rule passed, but heavy real investment alone would also pass it, so inflated earnings are not shown.
  key_stats:
    - "free cash after stock pay down 21.1 points, to 39.9% of profits"
    - "12.4 points from capex, 10.3 from operating cash lagging profit"
    - "operating cash 1.14 times profits, from 1.21"
  confidence: 50
  numbers:
    - "**61.0%** to **39.9%**"
    - "-21.1pp"
    - "| Capex rising against profit | **-12.4 points** |"
    - "| Operating cash falling against profit | **-10.3 points** |"
    - "1.21 to 1.14"
  source_file: studies/11-2026-growth-value-derating/RESULTS.md
  run_date: 2026-12-25
  valid_until: 2027-01-08
  owner: fx-115
  links_to: [ud-growth-value-derating-cash-backed-catch-up]
  people: []
- id: ud-growth-value-derating-cash-backed-catch-up
  study: studies/11-2026-growth-value-derating
  type: quant
  region: US
  topic: equities
  hypothesis: Growth's earnings catch-up is backed by cash, with cash conversion holding up and estimate revisions positive.
  verdict: inconclusive
  finding: Changed from killed. The cash measure falls whenever companies invest more, so it cannot tell cash-backed earnings from inflated ones.
  key_stats:
    - "cash conversion down 21.1 points against a 10-point limit"
    - "12.4 of those points are capex; without them the fall is 8.7"
    - "without Tesla the fall apart from capex is 15.3 points"
  confidence: null
  numbers:
    - "-21.1pp against a floor of -10pp"
    - "A's 10-point limit"
    - "the fall is 8.7 points** (21.1 minus 12.4)"
    - "Without Tesla, the fall apart from capex is 15.3 points"
  source_file: studies/11-2026-growth-value-derating/RESULTS.md
  run_date: 2026-12-25
  valid_until: 2027-01-08
  owner: fx-115
  links_to: [ud-growth-value-derating-inflated-estimates]
  people: []
```

## studies/11-2026-retail-vs-funds-ai-selloff

Status: complete | Run: 2026-11-30 | Source: studies/11-2026-retail-vs-funds-ai-selloff/RESULTS.md

```yaml
- id: ud-retail-vs-funds-ai-selloff-retail-absorbs
  study: studies/11-2026-retail-vs-funds-ai-selloff
  type: quant
  region: US
  topic: equities
  hypothesis: In Nasdaq selloffs since 2018, retail investors bought leveraged long ETFs and sold leveraged inverse ETFs.
  verdict: weak
  finding: Partly. Leveraged long ETF shares rose in 8 of 12 selloffs and inverse shares fell in 11 of 12, but only the 3x funds grew consistently.
  key_stats:
    - "leveraged long shares rose in 8 of 12 selloffs, short of the 70% bar"
    - "inverse shares fell in 11 of 12"
    - "TQQQ shares rose in 11 of 12"
  confidence: 45
  numbers:
    - "R1 rose in **8 of 12** episodes (67%), R2 fell in **11 of 12** (92%)"
    - "R1 up in >= 70%"
    - "only through the 3x funds"
    - "TQQQ shares rose in **11 of 12** selloffs"
  source_file: studies/11-2026-retail-vs-funds-ai-selloff/RESULTS.md
  run_date: 2026-11-30
  valid_until: 2026-12-18
  owner: fx-115
  links_to: [ud-retail-vs-funds-ai-selloff-funds-lead]
  people: []
- id: ud-retail-vs-funds-ai-selloff-funds-lead
  study: studies/11-2026-retail-vs-funds-ai-selloff
  type: quant
  region: US
  topic: equities
  hypothesis: Hedge-fund futures positioning changes come before changes in retail investor sentiment.
  verdict: inconclusive
  finding: Unclear. Fund positioning and investor sentiment moved together in the same week, so weekly data cannot show which moved first.
  key_stats:
    - "same-week correlation -0.34 over 445 weeks"
  confidence: 45
  numbers:
    - "(corr **-0.34**, NW t **-6.83**, n = **445** weeks)"
  source_file: studies/11-2026-retail-vs-funds-ai-selloff/RESULTS.md
  run_date: 2026-11-30
  valid_until: 2026-12-18
  owner: fx-115
  links_to: [ud-retail-vs-funds-ai-selloff-retail-absorbs]
  people: []
```

## quick-lookups/2026-12-15-bank-bear-signal

Status: complete | Run: 2026-12-15 | Source: quick-lookups/2026-12-15-bank-bear-signal/RESULT.md

```yaml
- id: ud-bank-bear-signal-downside
  study: quick-lookups/2026-12-15-bank-bear-signal
  type: quant
  region: US
  topic: equities
  hypothesis: After bank stocks enter a bear market while the S&P 500 does not, the S&P 500 does worse than on comparable days.
  verdict: weak
  finding: Mixed, since six-month returns were not worse after bank bears, but a further 10% S&P drop followed 7 of 18 episodes, against 22.2% of comparable days.
  key_stats:
    - "S&P up 6.8% on average over 126 days after episodes, 4.5% on comparable days"
    - "further 10% fall after 7 of 18 episodes, 22.2% of comparable days"
  confidence: 55
  numbers:
    - "the S&P 500 averaged **+6.8%** over 126 days after an episode start, against +4.5% on matched days"
    - "a further fall of 10% or more within 126 days followed **7 of 18 episodes (38.9%)**, against **22.2%** of matched days"
  source_file: quick-lookups/2026-12-15-bank-bear-signal/RESULT.md
  run_date: 2026-12-15
  valid_until: null
  owner: fx-115
  links_to: [ud-bank-bear-signal-live-2026, ud-bank-bear-signal-x-claims]
  people: []
- id: ud-bank-bear-signal-live-2026
  study: quick-lookups/2026-12-15-bank-bear-signal
  type: quant
  region: US
  topic: equities
  hypothesis: A bank bear market without an S&P 500 bear market is under way in December 2026.
  verdict: supported
  finding: Yes, bank stocks are 23.4% below their August high while the broad market is 10.7% below its own, so a new episode has started.
  key_stats:
    - "bank index 23.4% below its high"
    - "broad market 10.7% below its high"
  confidence: null
  numbers:
    - "**-23.4%**"
    - "**-10.7%**"
  source_file: quick-lookups/2026-12-15-bank-bear-signal/RESULT.md
  run_date: 2026-12-15
  valid_until: null
  owner: fx-115
  links_to: [ud-bank-bear-signal-downside]
  people: []
- id: ud-bank-bear-signal-x-claims
  study: quick-lookups/2026-12-15-bank-bear-signal
  type: quant
  region: US
  topic: equities
  hypothesis: The X scan's episode count and median bank-bear length match our own data.
  verdict: inconclusive
  finding: Not under our definitions, which give 19 episodes and a median bank bear of 115 trading days; the source's definitions are unknown.
  key_stats:
    - "19 episodes since 1994 under our rule"
    - "median bank bear of 115 trading days"
  confidence: null
  numbers:
    - "our rule finds 19 episodes since 1994"
    - "**115 trading days**"
  source_file: quick-lookups/2026-12-15-bank-bear-signal/RESULT.md
  run_date: 2026-12-15
  valid_until: null
  owner: fx-115
  links_to: [ud-bank-bear-signal-downside]
  people: []
```

## quick-lookups/2026-12-18-nasdaq-death-cross

Status: complete | Run: 2026-12-25 | Source: RESULT.md

```yaml
- id: ud-nasdaq-death-cross-vs-matched
  study: quick-lookups/2026-12-18-nasdaq-death-cross
  type: quant
  region: US
  topic: equities
  hypothesis: After a Nasdaq-100 death cross, returns are no different from days with the same drawdown and no cross.
  verdict: inconclusive
  finding: Inconclusive, was "supported". No gap was found, but the test catches a 10-point one-year gap only 29.3% of the time, so moderate effects are not ruled out.
  key_stats:
    - "one-year return 21.67% after crosses, 19.87% on matched days"
    - "one-year gaps not ruled out: -8.3 to +12.3 points"
    - "none of 20 tests significant after correction"
  confidence: null
  numbers:
    - "We get **+21.67%** after crosses against **+19.87%** on matched days, at 252 sessions"
    - "None of the 20 tests survives correction."
    - "| 10 points | 24.8% | 33.8% | **29.3%** |"
    - "**-8.3 to +12.3 pts**"
  source_file: quick-lookups/2026-12-18-nasdaq-death-cross/RESULT.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-nasdaq-death-cross-rising-200, ud-nasdaq-death-cross-hiking, ud-nasdaq-death-cross-live-2026]
  people: []
- id: ud-nasdaq-death-cross-rising-200
  study: quick-lookups/2026-12-18-nasdaq-death-cross
  type: quant
  region: US
  topic: equities
  hypothesis: Death crosses with a rising 200-day average are followed by higher six-month returns than those with a falling one.
  verdict: inconclusive
  finding: Changed from killed. The rising group did worse, but 17 against 8 cases could only find a gap near 20 points.
  key_stats:
    - "six-month return 10.9% with a rising average, 14.7% with a falling one"
    - "gap likely between -20.0 and +12.5 points"
    - "a 5-point gap would be found 15% of the time"
  confidence: null
  numbers:
    - "126d mean +10.9% rising vs +14.7% falling"
    - "**90% range: -20.0 to +12.5 points** (17 against 8 cases)"
    - "17 against 8 cases could only find a gap near 20 points"
    - "smallest effect that matters 5 points over six months"
    - "chance of finding it 15%"
  source_file: quick-lookups/2026-12-18-nasdaq-death-cross/RESULT.md
  run_date: 2026-12-25
  valid_until: null
  owner: fx-115
  links_to: [ud-nasdaq-death-cross-vs-matched]
  people: []
- id: ud-nasdaq-death-cross-hiking
  study: quick-lookups/2026-12-18-nasdaq-death-cross
  type: quant
  region: US
  topic: equities
  hypothesis: Death crosses during a Fed hiking cycle are followed by weaker six-month returns than other crosses.
  verdict: weak
  finding: The direction fits, 4.3% against 15.8% over six months, but only 8 hiking crosses exist and one loss in 2000 drives the gap.
  key_stats:
    - "six-month return 4.3% in hiking cycles, 15.8% otherwise"
    - "8 hiking-cycle crosses"
  confidence: null
  numbers:
    - "126d mean +4.3% hiking vs +15.8% not"
    - "**P4, hiking cycle (8 events):**"
    - "The hiking group's mean is pulled down by 2000-09-22 (-52.1% at 126 sessions)"
  source_file: quick-lookups/2026-12-18-nasdaq-death-cross/RESULT.md
  run_date: 2026-12-17
  valid_until: null
  owner: fx-115
  links_to: [ud-nasdaq-death-cross-vs-matched]
  people: []
- id: ud-nasdaq-death-cross-live-2026
  study: quick-lookups/2026-12-18-nasdaq-death-cross
  type: quant
  region: US
  topic: equities
  hypothesis: A Nasdaq-100 death cross printed in December 2026.
  verdict: supported
  finding: Yes, in mid-December, with the index 17.6% below its high and the long-term average still rising; outcomes are re-checked from January.
  key_stats:
    - "index 17.6% below its high at the cross"
  confidence: null
  numbers:
    - "**-17.6%**"
  source_file: quick-lookups/2026-12-18-nasdaq-death-cross/RESULT.md
  run_date: 2026-12-17
  valid_until: 2027-01-19
  owner: fx-115
  links_to: [ud-nasdaq-death-cross-vs-matched]
  people: []
```
