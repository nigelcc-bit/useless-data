# Validation gate: Study 1 (quantum-exposed supply)

Run 2026-11-29. Tolerances pre-registered in `PREREG.md` (commit 0969034). Latest complete month-end: **2026-10-31**. Data fresh to 2026-11-29 07:36:39+00:00 (height 978,040).

All benchmarks are verified only at search-excerpt level (`secondary` in `data/benchmarks.csv`): no source page could be fetched from this environment.

| Check | Measure | Ours | Benchmark | Tolerance | Result |
|---|---|---|---|---|---|
| V1 | Total exposed, 2026-10-31 | not computed | 6.04M (30.2%) | 5.436M to 6.644M | **BLOCKED** (needs row 3) |
| V2 | Structural, 2026-10-31 | **1.935M** (9.6% of 20.106M unspent) | 1.92M | 1.632M to 2.208M | **PASS** (+0.8% relative) |
| V3 | Operational, 2026-10-31 | not computed | 4.12M | 3.502M to 4.738M | **BLOCKED** (needs row 3) |
| V4 | Exposed share, early 2021 (mean of Jan-Mar month-ends) | not computed | 24.8% | 21.8% to 27.8% | **BLOCKED** (needs row 3) |

V2 detail at 2026-10-31: `pubkey` 1,714,619 BTC, `multisig` 58 BTC, `witness_v1_taproot` 219,881 BTC.
Descriptive (not a gate check): structural at 2026-05-31 = 1.921M BTC.

## Supply identity at the latest month-end

- Issued (subsidy schedule to height 974,043): 20,106,387.50 BTC
- Total unspent (excluding unspendable): 20,106,154.24 BTC
- Provably unspendable: 150 BTC fixed (genesis + 2 BIP30 duplicates) + 51.18 BTC in OP_RETURN outputs
- Residual (issued - unspendable - unspent): 32.08 BTC (coinbase under-claims and any other unclaimed subsidy)

## Why V1, V3 and V4 are blocked

Operational exposure needs each output's spend time and each address's first-spend time (`sql/06_exposure_monthly.sql`). Its dry run over full history is **1,042.9 GB**: over the 300 GB per-query cap and over the 800 GB monthly cap. Per the pre-registered guard, it was not run. The same SQL ran on 2009-2012 (6.27 GB) and reconciles to the satoshi with the created-minus-spent totals.

## Options for the owner (nothing below has been run at full scale)

| Option | SQL | Full-history dry run | Delivers | Fits guards? |
|---|---|---|---|---|
| A. Exposure class x type, no age bands | `sql/06b_exposure_noage_flows.sql` | **594.7 GB** | V1, V3, V4; row 3 without age | Over 300 GB/query; fits December's 800 GB month |
| B. Full row 3 with age bands | `sql/06_exposure_monthly.sql` | **1,042.9 GB** | Everything incl. age bands (needed for the later irreducible phase) | Over both caps and over the 1 TB free tier |
| C. A in December, age bands later | 06b now, 06 split with stored intermediates | 594.7 GB + roughly 450 GB more | Same as B over two months | Needs intermediate tables of roughly 10-20 GB (sandbox storage is limited) |

Option A was tested on 2009-2012 (3.40 GB) and matches `06_exposure_monthly.sql` to within 6e-8 BTC across all 143 month-end x class cells. It cannot be split into sub-300 GB jobs without storing a per-address first-spend table, because each half needs the full address history.
