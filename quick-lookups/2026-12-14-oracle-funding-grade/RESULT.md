# Oracle FQ2 FY27: is funding the grade? (result)

Run 2026-12-15 (run 2, after the US close). Pre-registration: [`PREREG.md`](PREREG.md), hash-locked before the print, with one data-source amendment (Yahoo to IBKR, 15 Dec, bars unchanged). Run 1 classified the bars: [`RUN1.md`](RUN1.md).

Nothing here is a trading recommendation.

> **Reviewed by Nigel 16 Dec 2026: FUNDING WORSE kept as pre-registered (precedence rule); the 10-Q shows the $15.7bn facility undrawn, which favours the alternative HELD reading; neither reading changes P1 or P2.**

```
VERDICT P1: CONTRADICTED-ONCE | n = 1
Claim: when the funding score is not 0, sign(day-1 abnormal return) = sign(funding score)
Funding score -3 (alt. reading -1) | abnormal return +11.02%, z = +3.95 -> signs differ
Method: ORCL on SPY and (IGV - SPY), OLS, 252 trading days to 14 Dec 2026; AR on 15 Dec, intercept excluded
Data: IBKR daily closes (dividends added back on ex-dates), 11 Dec 2025 to 15 Dec 2026 | Variants counted: 2 sector ETFs
```

```
VERDICT P2: CONTRADICTED-ONCE | n = 1
Claim: when EPS and funding point opposite ways, the return follows funding
EPS direction +1 (BEAT) vs funding score -3 -> testable; AR +11.02% followed EPS, not funding
```

```
P3 (descriptive, no verdict label): SMALLER
|raw ORCL return| 9.86% vs implied move of record 14.9% (MarketChameleon) -> ratio 0.66
```

**Conclusion.** On this one event the market did not grade Oracle on the funding bars. Every scored funding bar came in on the bad side (capex hot, FCF worse, funding wording classified worse), EPS beat, and ORCL rose **+9.86%** raw, **+11.02%** abnormal (z = **3.95**, well outside normal daily noise). The move followed EPS, and both robustness lines agree in sign. This is one event and supports no rate or generalisation (small-sample-truth: one trial of one).

**Rival explanation (the beauty-contest read in the PREREG):** with 5y CDS at a record and the stock 60.8% off its high, the market may have been grading *relief* that funding was "fully funded through FY2030" and that the 2H FY27 FCF guide (about -5bn) implies a much smaller burn, not the quarter's absolute bars. The PREREG scored absolute bars on purpose, so this reading is not tested here; it is the obvious thing to check across more events in `data/event_log.csv`.

## Bars (from run 1, re-checked against the 10-Q)

| Bar | Threshold | Actual | Classification | Source |
|---|---|---|---|---|
| EPS (non-GAAP diluted) | BEAT >= 1.93; MISS <= 1.85 (bar 1.89) | 2.04 | **BEAT** (+1 EPS direction) | Release |
| Capex (cash, quarter) | HOT > 26bn; CONTAINED <= 22bn (bar 22bn) | 30.825bn | **CAPEX HOT** (-1) | Release; 10-Q six months 59,324 less FQ1 28,499 |
| FCF = OCF - capex | BETTER > -12bn; WORSE < -17bn (bar -14.4bn) | -24.418bn (OCF 6.407bn) | **FCF WORSE** (-1) | Release; 10-Q six-month OCF 29,510 less FQ1 23,103 |
| Outside funding | PREREG outside-funding rule | quotes in `data/funding_quotes.md` | **FUNDING WORSE** (-1), Reviewed by Nigel 16 Dec 2026: FUNDING WORSE kept as pre-registered (precedence rule); the 10-Q shows the $15.7bn facility undrawn, which favours the alternative HELD reading; neither reading changes P1 or P2; alt. HELD (+1) | Release, call transcript (third party), 10-Q |
| FY27 capex guide | recorded | 90-95bn | held | Release |
| RPO | descriptive | 638bn | -26bn q/q (-3.9%) | Release; 10-Q |
| **Funding score** | -3 to +3 | **-3** (alt. -1) | negative either way | |
| **EPS direction** | | **+1** | BEAT | |

**10-Q check (filed 15 Dec 2026, accepted 21:10 UTC, after the scored close):** capex, OCF and RPO match the release, so no bar changes. The 10-Q describes the facility as a "secured delayed draw term loan credit agreement with a supplier that provides for aggregate commitments of up to $15.7 billion", entered in FQ2, with "no borrowings ... outstanding" at 30 Nov 2026. Verbatim text is added to `data/funding_quotes.md` for the review. Because it was filed after the 15 Dec close, it cannot have driven the scored return.

## Returns (close 14 Dec to close 15 Dec 2026, IBKR)

| Item | Value |
|---|---|
| ORCL raw | **+9.86%** (98.60 to 108.32) |
| SPY | -1.27% |
| IGV | +0.62% |
| Model-expected ORCL return | -1.16% |
| **Abnormal return (scored)** | **+11.02%** |
| Residual SD (estimation window) | 2.79% a day |
| **z** | **3.95** |
| Model fit (252 days) | b_m 2.145, b_s 0.824, R² 0.481 (PREREG pre-print fit on Yahoo to 11 Dec: R² 0.471, residual SD 2.85%) |

After-hours on 14 Dec (descriptive, from run 1): high +7.10%, +1.43% at 18:59 ET.

## Robustness (reported, not scored)

| Line | Value | Same sign as scored AR? |
|---|---|---|
| ORCL minus ^NDX (raw) | **+10.71%** (^NDX -0.86%; QQQ -0.83%) | yes |
| AR with SMH in place of IGV | **+12.38%**, z 3.93 (R² 0.340) | yes |

## Peers, day 1 (descriptive): raw return and minus ^NDX

| Ticker | Return | Minus ^NDX |
|---|---|---|
| NVDA | -3.56% | -2.70% |
| AVGO | +0.53% | +1.38% |
| MU | +0.49% | +1.34% |
| CRWV | +4.27% | +5.13% |
| AMD | +1.78% | +2.64% |

CRWV, the other heavily debt-funded AI builder in the set, had the largest relative gain; NVDA, Oracle's main GPU supplier, fell. One day, descriptive only.

## Same-day news on 15 Dec 2026 (next to the verdicts)

Headlines found; article bodies were mostly paywalled or blocked, so treat these as context, not checked facts:
- WSJ live coverage, 15 Dec: "Dow Drifts Into Red for Year; Oracle Shares Rally".
- StockTitan, 15 Dec: "Stocks Give Up Early Gains" (index funds opened higher, then gave up gains; Oracle rose).
- Yahoo Finance headline on the ORCL page (date not confirmed as 15 Dec): "Dow erases 2026 gains, S&P 500 and Nasdaq sink as Nvidia stock falls, Fed angst grips markets".
- Pre-open, 15 Dec: "Oracle Earnings Give Stock Futures a Lift" (live-blog headline).

The broad tape was down (SPY -1.27%, ^NDX -0.86%), so the market factor worked against ORCL, not for it. No Oracle-specific news other than the print and call was found for 15 Dec.

## Limitations

- **n = 1.** The verdicts are SUPPORTED-ONCE / CONTRADICTED-ONCE labels only. One contradiction does not show that funding never matters.
- **FCF bar from one unnamed aggregator** (Seeking Alpha / Mott Capital summary of a paywalled article). The miss is large (-24.4bn vs WORSE < -17bn), so any reasonable bar gives the same class.
- **Capex bar is guide arithmetic** (TIKR), not consensus. Compound's 30.0bn model would still classify 30.825bn as HOT under the frozen > 26bn threshold.
- **Funding wording is a judgement**, Reviewed by Nigel 16 Dec 2026: FUNDING WORSE kept as pre-registered (precedence rule); the 10-Q shows the $15.7bn facility undrawn, which favours the alternative HELD reading; neither reading changes P1 or P2; both readings give a negative funding score, so P1 and P2 do not depend on it.
- **Data source amendment:** prices are IBKR daily closes, not Yahoo adjusted closes (PREREG deviation, 15 Dec, before the open). IBKR bars are unadjusted; dividends with ex-dates in the window were added back (ORCL 4 x 0.50, SPY 4, IGV 1, SMH 1; `data/ibkr_daily/dividends.csv`). None fall on 15 Dec.
- Absolute bars ignore relief versus fears (see rival explanation). Positioning was not measured.
- Same-day macro news could only be read from headlines.
- Style factors omitted (Ken French data not yet published), as disclosed in the PREREG.

## Reproduce

```
python3 classify_run1.py   # bars (run 1)
python3 run2.py            # day-1 scoring -> outputs/day1_scoring.json, outputs/returns_day1.csv
```

Inputs: `data/ibkr_daily/` (closes, dividends, event window; see `SOURCE.md`), `outputs/bars_classified.csv`. The event is appended to `data/event_log.csv` for the later multi-company study.

Kill basis: ud-oracle-funding-grade-p1-funding-sign | fact
Kill basis: ud-oracle-funding-grade-p2-eps-vs-funding | fact
