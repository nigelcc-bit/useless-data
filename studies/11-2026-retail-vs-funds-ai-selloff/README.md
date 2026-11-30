# studies/11-2026-retail-vs-funds-ai-selloff

Study 6: in AI-led Nasdaq selloffs, do funds lead and retail absorb, or does retail fear lead and funds amplify?

**Status:** pre-registered (`PREREG.md`, 30 Nov 2026). Waiting on the data pack
(`positioning_retail_sentiment_pack.zip`) and on CFTC 2018-2021 access. No flow, sentiment or
positioning statistic has been computed.

Nothing here is a trading recommendation.

## Done so far

- `src/fetch_yahoo.py`: NDX, QQQ, SMH, SOXX daily OHLCV, 2017-06-01 to 2026-11-27 (`data/raw/MANIFEST.csv`).
- `src/episodes.py`: the 12 pre-registered NDX episodes (`outputs/episodes.csv`, listed in PREREG).

## Final step

Add or update this study's section in FINDINGS.md (repo root), then run
`python scripts/check_findings.py`. Re-runs replace the section; they never
add a second one.
