# 11-2026-quantum-exposed-supply

Crypto Archives, Study 1. How much BTC is quantum-exposed, how has it changed since 2009, and how much is irreducible?

**Status:** phase 1 (data gather) partly done, 29 Nov 2026. Pre-registration: [`PREREG.md`](PREREG.md). Nothing here is a trading recommendation.

- Validation gate: [`outputs/validation.md`](outputs/validation.md). V2 (structural) passes. V1, V3 and V4 are blocked: the exposure query is over the BigQuery per-query cap and waits on the owner's decision.
- Data provenance: [`data/README.md`](data/README.md). BigQuery ledger: [`outputs/bq_ledger.csv`](outputs/bq_ledger.csv).
- SQL in `sql/`, Python in `src/` (`run_queries.py` -> `build.py`, `build_row5.py`; `fetch_market.py`).

## Final step

Add or update this study's section in FINDINGS.md (repo root), then run
`python scripts/check_findings.py`. Re-runs replace the section; they never
add a second one. (The checker does not yet recognise `crypto-archives/` headings; see `../../README.md`.)
