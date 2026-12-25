# Quick lookups

Fast, single-question research: a beta check, a regime read, a quick
backtest sanity test. Lighter than a full study under `studies/`, but kept
so the work can be found and reused later.

Nothing here is a trading recommendation.

## Convention

One folder per lookup: `quick-lookups/YYYY-MM-DD-<slug>/`

| File | Purpose |
|---|---|
| `PREREG.md` | Question, method, thresholds and verdict rule, committed **before** results |
| `run.py` | Self-contained script; reruns end to end |
| `data/` | Small processed inputs (CSV). Raw API payloads go in `data/raw/` and are not committed |
| `outputs/` | Charts, tables, trial ledger |
| `RESULT.md` | Verdict card (Tier 1) plus short notes |

Light version of `RESEARCH_PROTOCOL.md`: pre-register, count every variant
tried, report killed results as prominently as survivors, filtered (not
smoothed) signals for anything decision-related. If a lookup grows into a
real question, promote it to `studies/` with `scripts/new_study.py`.

## Index

| Date | Lookup | Question | Verdict |
|---|---|---|---|
| 2026-11-25 | [mu-regime-read](2026-11-25-mu-regime-read/) | Is MU's 2026 selloff a regime change or a flush? (HMM, since 2010) | **WEAK**: vol regime since Aug 2025; selloff leg flush-sized so far |
| 2026-11-26 | [thanksgiving-week-drawdown](2026-11-26-thanksgiving-week-drawdown/) | Do Thanksgiving-week seasonals hold, and does entering in a 10-20% correction change the outlook? (S&P 500 1950-2025) | **v2**: C1 **WEAK**, C2 **INCONCLUSIVE** (rule: KILLED; a complete fade would be found 27% of the time), C3 **INCONCLUSIVE**, C4 **WEAK**; interim until 2027-01-04 re-run |
| 2026-11-27 | [token-pricing](2026-11-27-token-pricing/) | Are falling AI token prices a crack in the AI revenue thesis, or Jevons-style elastic demand? How much is mix? (Ramp AI Index, Anthropic 424B4) | **v2**: **INCONCLUSIVE** (pre-registered rule: KILLED; reviewer note found two spec flaws, one leg met largely by construction); forward test scored from 2027-01-10 |
| 2026-12-14 | [oracle-funding-grade](2026-12-14-oracle-funding-grade/) | Does the market grade an AI builder on funding rather than EPS? (Oracle FQ2 FY27, day-1 abnormal return, n = 1) | P1 **CONTRADICTED-ONCE**, P2 **CONTRADICTED-ONCE** (AR +11.02%, z 3.95, followed the EPS beat); P3 SMALLER (9.86% vs 14.9% implied); funding WORSE kept after review (alt. HELD; verdicts unchanged) |
| 2026-12-15 | [bank-bear-signal](2026-12-15-bank-bear-signal/) | When bank stocks enter a bear market but the S&P 500 does not, does the S&P 500 do worse afterwards? (KBW Bank Index vs S&P 500, 1994-2026) | **WEAK** (55%): 126-day returns not worse (+6.8% vs +4.5%), but further 10% falls more common (38.9% vs 22.2%); 19 episodes, one live since 2026-12-10 |
| 2026-12-18 | [nasdaq-death-cross](2026-12-18-nasdaq-death-cross/) | After a Nasdaq death cross, are returns any different from days with the same drawdown and no cross? (NDX 1985-2026, Composite 1971-2026) | **v2**: P2 **INCONCLUSIVE** (pre-registered rule: SUPPORTED; no gap found, but a 10-point one-year gap would be caught only 29% of the time): NDX 1-year +21.67% after crosses vs +19.87% matched, BH p 0.845. **v3**: P3 (rising 200-day) **INCONCLUSIVE**, opposite sign, 17 against 8 cases; P4 expected sign, not significant; live cross 15 Dec 2026, re-check 2027-01-19 |
