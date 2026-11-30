# studies/11-2026-retail-vs-funds-ai-selloff

Study 6: in AI-led Nasdaq selloffs, do funds lead and retail absorb, or does retail fear lead and funds amplify?

Pre-registered in [`PREREG.md`](PREREG.md) (30 Nov 2026, commit 0304cf9; data-mapping amendments A1 and A2). Full results: [`RESULTS.md`](RESULTS.md). Nothing here is a trading recommendation.

## Answer

**H1 WEAK, H2 INCONCLUSIVE, H3 descriptive.**

- **Retail leaned in, mostly through 3x funds.** In 12 Nasdaq-100 selloffs of 10% or more since 2018, leveraged long ETF shares (equal-weight R1) rose in 8 of 12, below the pre-set 70% bar. Inverse shares fell in 11 of 12.
  - TQQQ alone rose in 11 of 12.
  - The 2x funds QLD and SSO mostly shrank.
- **No lead-lag found.** Hedge-fund futures positioning and AAII sentiment moved together within the same week (corr -0.34). The weekly data does not show either one moving first, so neither B ("funds first") nor A ("retail fear first") is shown.
- **Mechanical flow is material.** Leveraged-ETF rebalancing is typically 6.0% of QQQ dollar volume, and 16.0% on days the Nasdaq-100 moves 3% or more. On 27 Nov positions, a -5% day would force about $11.0bn of Nasdaq-fund selling, down from $15.1bn at the 6 Oct high.
- **Oct-Nov 2026 (descriptive only; seen before registration):**
  - TQQQ shares rose from 483m to 610m.
  - Leveraged-ETF flow was net bearish (-6.0bn) in the three weeks around the 6 Oct high.
  - Dip-buying (+25.0bn) started in the week hedge-fund selling was first reported.

Re-read due mid-December 2026, when JPM's November Retail Radar and Robinhood's November metrics are out.

## Reproduce

```bash
cd studies/11-2026-retail-vs-funds-ai-selloff
python run_all.py            # seed 7; writes outputs/ (tables, trials.csv, results.json, 6 charts)
python -m pytest -q tests    # fixture gates: episodes, TQQQ file, CFTC splice, formula and lag checks
```

Data: `data/raw/` (pack CSVs, README_datapack.md, Yahoo and CFTC pulls; `MANIFEST.csv`). Fetch scripts: `src/fetch_yahoo.py`, `src/fetch_yahoo_extra.py`, `src/fetch_cftc.py`.

## Final step

Add or update this study's section in FINDINGS.md (repo root), then run
`python scripts/check_findings.py`. Re-runs replace the section; they never
add a second one.
