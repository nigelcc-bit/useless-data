# Data sources

Pulled 2026-12-17 from about 13:12 UTC (Yahoo) and 13:14 UTC (FRED API). Raw payloads are in `data/raw/` (not committed). Price indices only, no dividends.

| File | Source | URL | Rows | First | Last |
|---|---|---|---|---|---|
| `yahoo_ixic.csv` | Yahoo chart API `^IXIC` (core/ingest/yahoo.py) | https://query1.finance.yahoo.com/v8/finance/chart/%5EIXIC | 14,084 | 1971-02-05 | 2026-12-16 |
| `yahoo_ndx.csv` | Yahoo chart API `^NDX` (core/ingest/yahoo.py) | https://query1.finance.yahoo.com/v8/finance/chart/%5ENDX | 10,383 | 1985-10-01 | 2026-12-16 |
| `yahoo_dji.csv` | Yahoo chart API `^DJI` (core/ingest/yahoo.py) | https://query1.finance.yahoo.com/v8/finance/chart/%5EDJI | 8,802 | 1992-01-02 | 2026-12-16 |
| `fred_nasdaqcom.csv` | FRED API `series/observations` NASDAQCOM, vintage 2026-12-17 (via Firecrawl FRED provider) | https://fred.stlouisfed.org/series/NASDAQCOM | 14,085 | 1971-02-05 | 2026-12-16 |
| `fred_nasdaq100.csv` | FRED API `series/observations` NASDAQ100, vintage 2026-12-17 (via Firecrawl FRED provider) | https://fred.stlouisfed.org/series/NASDAQ100 | 10,321 | 1986-01-02 | 2026-12-16 |
| `fred_fedfunds.csv` | FRED API `series/observations` FEDFUNDS, vintage 2026-12-02 (via Firecrawl FRED provider) | https://fred.stlouisfed.org/series/FEDFUNDS | 683 | 1970-01-01 | 2026-11-01 |

## Data-gap notes

- **FRED access.** `fredgraph.csv` and ALFRED reset the connection from this session (HTTP/2 INTERNAL_ERROR), so FRED series came from the FRED API through Firecrawl's FRED provider. The API serves the same FRED series; the vintage is recorded above.
- **NDX splice.** The brief says FRED `NASDAQ100` is date-shifted in about 2003-2005; that note was not found in `studies/2026-11-exhaustion-model/README.md`. Our check: FRED and Yahoo differ by more than 0.5% on 201 days, all 1986-2005 (max 2.50%, 2001-09-26). In 2003-05 the same-day return correlation is 0.90 and the one-day lead and lag correlations are -0.06 and -0.14, so it is a level disagreement rather than a clean one-day shift. They agree from 2006.
- **Splice kill condition fired.** On the 2003-02-13 NDX death cross, FRED and Yahoo differ by 1.41% (> 0.5%), so per PREREG the tests use Yahoo `^NDX` for all NDX dates.
- **Composite.** FRED `NASDAQCOM` and Yahoo `^IXIC` differ by more than 0.5% on 108 days (mostly 1981-85 and 2003-04, max 4.68%), but give identical death-cross dates.
- **Fed funds.** `fed-watchers` was not read; FRED `FEDFUNDS` was pulled directly, as the brief allows.
- **Latest close.** Data ends 2026-12-16. No 17 Dec close existed at pull time (08:12 ET). IBKR was not used.
- **Breadth.** No constituent data, so the "74 sessions of weak breadth" claim is not checked.
