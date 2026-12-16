# Run 1 (15 Dec 2026, about 00:10 UTC): bars classified, day-1 return NOT scored

Note (16 Dec 2026): the funding review is closed; see RESULT.md and data/funding_quotes.md. This file records run 1 as it stood on 15 Dec.

Day-1 return, AR, P1-P3 need the 15 Dec US close and are run 2. Nothing here is a verdict.

| Bar | Actual | Threshold | Classification |
|---|---|---|---|
| EPS (non-GAAP diluted) | 2.04 | BEAT >= 1.93 | **BEAT** (+1) |
| Capex (cash, quarter) | 30.825bn | HOT > 26bn | **CAPEX HOT** (-1) |
| FCF (OCF 6.407bn minus capex) | -24.418bn | WORSE < -17bn | **FCF WORSE** (-1) |
| Outside funding | quotes in `data/funding_quotes.md` | PREREG rule | **FUNDING WORSE** (-1), PENDING NIGEL REVIEW; alternative reading HELD |
| FY27 capex guide | 90-95bn | recorded | held |
| RPO | 638bn | recorded | -26bn q/q (-3.9%) vs 664bn |

- **Funding score: -3** (alternative reading: -1). Negative under either reading, so the P1 sign test does not depend on the funding judgement.
- **EPS direction: +1.** EPS and funding have opposite non-zero signs, so P2 will be testable in run 2.
- After-hours (descriptive): 98.60 close, high 105.60 (+7.10%), 100.01 (+1.43%) at 18:59 ET. See `outputs/after_hours_20261214.md`.
- 10-Q: not filed at run time (CFO said it would be filed 15 Dec). Run 2 should check it for the $15.7bn vendor facility wording and any change to the bars.
- Sources: release https://investor.oracle.com/investor-news/news-details/2026/Oracle-announces-Strong-Q2-Results-beating-revenue-guidance-by-nearly-1-billion/default.aspx ; call transcript (third-party) in `data/funding_quotes.md`.
- Price source: IBKR, per the 15 Dec data-source deviation in PREREG.md.

Reproduce the classification: `python3 classify_run1.py`.
