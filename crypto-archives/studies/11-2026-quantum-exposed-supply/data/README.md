# Data provenance: Study 1 (quantum-exposed supply)

All files pulled 2026-11-29. BigQuery source: `bigquery-public-data.crypto_bitcoin` (all four objects are views; partition pruning works on `block_timestamp`), billed to project `rapid-spider-516206-e3`. Every job is logged in `../outputs/bq_ledger.csv`; bytes below are the full-history run (tests and reruns are extra; see the ledger). BTC = satoshi / 1e8. Only aggregates were downloaded.

| File | Content | Source / query | Bytes billed (full run) | Notes |
|---|---|---|---|---|
| `../outputs/freshness.json` | Latest block and row counts per table | `sql/01`, `sql/02`; inputs/outputs counts are sums from `sql/03`, `sql/04` | 0.02 + 11.91 GB | Latest block 2026-11-29 07:36:39 UTC, height 978,040 |
| `unspent_by_type_monthly.csv` | Month-end unspent BTC by script type, 2009-01 to 2026-11 (Nov partial, flagged) | cumulative `sql/03` created minus `sql/04` spent; `src/build.py` | 156.95 + 140.25 GB | `nulldata` rows are provably unspendable. Excludes genesis + 2 BIP30 duplicate coinbases (150 BTC) |
| `exposure_monthly.csv` | **Not produced.** Class x type x age band | `sql/06` (1,042.9 GB) or `sql/06b` no-age (594.7 GB) | not run | Over the 300 GB per-query cap; owner decision. See `../outputs/validation.md` |
| `issued_supply_monthly.csv` | Cumulative subsidy, unspendable (fixed + OP_RETURN), total unspent, residual | `sql/05` (block heights) + `src/supply.py` subsidy schedule; `sql/07` for special coinbases | 0.02 GB (+0.03 GB) | Residual at 2026-10-31: 32.08 BTC (under-claimed coinbase etc.) |
| `dormant_spends_daily.csv` | Daily BTC spent from outputs aged >= 10 years (3,652.5 days) at spend, 2019-01-03 to 2026-11-28 | `sql/09` (inputs joined to the spent output's transaction time); `src/build_row5.py` | 250.59 GB | Zero-filled days. Cross-check: 2025-07-04 = 80,014.93 BTC (press: about 80,000) |
| `p2pk_spends.csv` | Every P2PK spend 2013-01-01 to 2026-11-28, aggregated per block: date, timestamp, height, BTC, n_inputs | `sql/08` | 93.26 GB | **No txid**: the txid column alone adds about 236 GB. Height identifies the block. Most 2013-14 rows are miners spending recent P2PK coinbases, not old coins |
| `benchmarks.csv` | Published exposed-supply estimates | Web search excerpts (research subagent) | n/a | `verified=secondary` on every row: no page could be fetched from this environment. Re-verify before citing |
| `entity_exposure_reference.csv` | Exchange exposure snapshots (Glassnode May 2026; Schultze-Kraft Oct 2026) | Web search excerpts | n/a | Reference only, secondary |
| `quantum_events_DRAFT.csv` | 36 candidate quantum events, 2019-2026 | Web search excerpts | n/a | **DRAFT**: owner reviews and freezes. Not joined to prices |
| `dormant_moves_reference_DRAFT.csv` | 12 press-reported dormant-coin moves | Web search excerpts | n/a | DRAFT reference for the later event study |
| `btc_price_daily.csv` | Daily close and volume | yfinance BTC-USD (2014-09-17+, close and USD volume); CoinMetrics community `PriceUSD` (2010-07-18+, no volume) fills earlier dates; `src/fetch_market.py price` | n/a | `close_source` column marks which. Overlap median abs diff 0.15%, max 5.1% |
| `btc_dvol_daily.csv` | Deribit DVOL (BTC) daily OHLC, 2021-03-24+ | Deribit `public/get_volatility_index_data`; `src/fetch_market.py dvol` | n/a | |
| `btc_funding_daily.csv` | Daily mean funding: Deribit BTC-PERPETUAL `interest_8h` (2019-05-01+), OKX BTC-USDT-SWAP 8h rate | Deribit `public/get_funding_rate_history`; OKX `public/funding-rate-history`; `src/fetch_market.py funding` | n/a | Binance (HTTP 451) and Bybit (403) geo-block this host. OKX's public endpoint only returns about 3 months (from 2026-08-26) |

## Definitions in code

- Structural types: `pubkey`, `multisig`, `witness_v1_taproot` (as named in the dataset). `anchor` (pay-to-anchor) has no key and no address, so it is never exposed.
- Unspendable coinbases are matched on exact block timestamp + type + value (columns already scanned), not txid, to avoid billing the 266 GB hash column.

## Rerun

```bash
cd crypto-archives/studies/11-2026-quantum-exposed-supply
python src/run_queries.py test
python src/run_queries.py full
python src/build.py
python src/build_row5.py
python src/fetch_market.py all
```
