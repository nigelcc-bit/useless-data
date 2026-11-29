# PREREG: Quantum-exposed BTC supply (Crypto Archives, Study 1)

**Date frozen:** 29 Nov 2026 (this file is committed before any BigQuery query that returns data; dry runs and free table-metadata reads may precede it).

**Title:** How much BTC is quantum-exposed, how has it changed since 2009, and how much is irreducible?

Nothing here is a trading recommendation.

Governing rules: [`RESEARCH_PROTOCOL.md`](../../../RESEARCH_PROTOCOL.md). Every revision below is dated and keeps the original text.

## Scope of this session (phase 1)

Setup, pre-registration and data gathering only. No hypothesis tests and no market analysis. The only comparisons run are the validation gate below, which checks the measurement against published figures. It does not test a hypothesis.

## Data source

`bigquery-public-data.crypto_bitcoin` (tables `blocks`, `transactions`, `inputs`, `outputs`), queried from project `rapid-spider-516206-e3` (BigQuery sandbox). Column names are read from table metadata before use; any mismatch with the names used here is fixed in the SQL and recorded in `data/README.md`, without changing a definition.

Value unit: BTC = satoshi / 1e8.

## Measurement definitions

All measures are taken **as of each month-end m** (last second of the calendar month, UTC), **using only data with block_timestamp at or before m**.

- **Unspent at m:** an output created at or before m that was not spent at or before m (spend time = block_timestamp of the input that spends it, joined on `spent_transaction_hash`, `spent_output_index`).
- **STRUCTURAL exposure:** unspent outputs whose script type reveals a public key by design: P2PK (`pubkey`), bare multisig (`multisig`), Taproot (`witness_v1_taproot`). Structural status does not depend on time.
- **OPERATIONAL exposure:** unspent outputs of any other type whose address had already appeared as a spent input (public key or script revealed) at or before m. The address first-spend time is MIN(input block_timestamp) per address. Outputs with no address (empty `addresses`) cannot be operational. Reported split by script type.
- **NOT EXPOSED:** every other unspent output.
- **Age band** of an unspent output at m: m minus its creation block_timestamp, in days, with 1 year = 365.25 days. Bands: `<1y`, `1-3y`, `3-5y`, `5-10y`, `>10y` (lower bound inclusive, upper bound exclusive).
- **Denominator:** total unspent BTC at m. Also reported: cumulative issued supply at m (subsidy schedule from block height) and provably unspendable amounts where identifiable (OP_RETURN / `nulldata` outputs with value, the genesis-block coinbase, the two BIP30 duplicate coinbases at heights 91,842 and 91,880, and coinbase under-claims if computable). The identity "unspent = issued - unspendable - unclaimed" is checked and the gap is reported, not forced to zero.
- **Exposed share** = (structural + operational) / total unspent at m.

## Validation gate (pre-registered tolerances)

"Latest month-end" means the latest **complete** calendar month in the data. On 29 Nov 2026 that is 31 Oct 2026, unless the freshness check fails.

| Check | Our measure | Benchmark | Tolerance |
|---|---|---|---|
| V1 | Total exposed BTC, latest month-end | Glassnode 6.04M BTC (30.2%) | within +/-10% relative (5.436M to 6.644M) |
| V2 | Structural BTC, latest month-end | Glassnode 1.92M | within +/-15% relative (1.632M to 2.208M) |
| V3 | Operational BTC, latest month-end | Glassnode 4.12M | within +/-15% relative (3.502M to 4.738M) |
| V4 | Exposed share, early 2021 | about 24.8% (Glassnode co-founder) | within +/-3 percentage points (21.8% to 27.8%) |

"Early 2021" for V4 is operationalised as the **mean of the 31 Jan, 28 Feb and 31 Mar 2021 month-end shares**. Each of the three is also reported.

Descriptive only (not gate checks): the May 2026 month-end values next to Glassnode's article date, and the latest month-end next to the co-founder's 6.26M / 31.2% (Oct 2026).

**If any check fails:** STOP. Write the gap and the likely definitional reason into `outputs/validation.md`. Definitions are **not** tuned to force a match. The owner decides the next step. A benchmark that cannot be verified from its source is reported as such, and its check is marked `UNVERIFIED BENCHMARK` alongside the pass or fail.

## Later phases (written now, run in a later session)

- **Irreducible share:** BTC that is exposed and unmoved for over 10 years at the latest month-end, total and by class and script type. Compared with the 2.3M BTC arXiv "Quantum Horizon" estimate (arXiv 2606.14484, to be verified).
- **Overhang event study:** BTC price, Deribit DVOL and perpetual funding around a frozen list of quantum events and dormant-coin moves. The event list (`data/quantum_events_DRAFT.csv`) is a draft until the owner reviews and freezes it. No price data is joined to events before that freeze. Hypotheses, windows and the test family for this phase are pre-registered in a dated revision of this file before any price analysis.

## BigQuery guards

- Dry-run every query first; log timestamp, purpose, bytes estimated and bytes billed to `outputs/bq_ledger.csv`.
- `maximum_bytes_billed` on every job. Hard caps: **300 GB per query, 800 GB total per calendar month**. A query over a cap is redesigned (fewer columns, partition filters, split across months), never forced.
- Every query is tested on 2009-2012 first and sanity-checked before the full run.
- Only aggregated results are exported (CSV to `data/`). No row-level downloads.

## Revisions

(none)
