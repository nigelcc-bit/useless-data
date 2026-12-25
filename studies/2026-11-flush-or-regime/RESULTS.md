Version: v3, 2026-12-25

# RESULTS — Flush or regime change?

**v3 changes two labels, not a number or a rule.** H2 (see-saw) goes from killed to **inconclusive**, and H3 (crowding) from unsupported to **inconclusive**. Neither idea is revived: both are unproven. See [Could the tests have found it?](#could-the-tests-have-found-it-v3-25-dec-2026), [`REVISIONS.md`](REVISIONS.md) and the frozen [v2](versions/v2/RESULTS.md).

**What would change the book** (why this study exists):

- **If H2 and H5 hold and L(5) is positive** → flush; supplier-heavy book is positioned correctly; patience. **Outcome #1 is not triggered:** H2 was required and is **unproven** (v3; v2 said killed, K004). As far as shown, the seesaw is description, not signal.
- **If H4 rejects stability and the layer dummy dominates in November** → profit pool moved toward builders; a book with zero builder exposure is one bet expressed ten ways. **Outcome #2 is not triggered (v2):** with a corrected test H4 does not reject (p=0.17). v1 said it was triggered. The rotation is unproven, not disproved.
- **If H1 shows semis have a materially worse continuation base rate than the S&P** → the 6 Nov "don't sell into the hole" inference does not apply to this book; size differently before the next leg.
- **If H3 flips and valuation dominates** → crowding framework from July/October/November is wrong; three prior notes need retracting.

### Outcomes scorecard (pre-registered) — final

| # | Pre-registered outcome | Status |
|---|---|---|
| 1 | H2 + H5 hold and L(5) > 0 → flush / patience | **Not triggered** (v3; v2 said dead) — H2 inconclusive; H5 PRIOR ONLY |
| 2 | H4 rejects + layer dominates November → profit pool to builders | **Not triggered** (v2; v1 said triggered). H4 does not reject; low power |
| 3 | H1 semis worse continuation than S&P → Call 5 does not apply | **Inconclusive** (H1b 40%; Call 5 does not transfer — K002) |
| 4 | H3 flips, valuation dominates → retract crowding notes | **Not triggered**; crowding unproven (v3; v2 said unsupported, K003) |

Fill **Result** and **Decision** only after code runs. Do not edit hypotheses after seeing results.

| ID | Hypothesis | Null | Decision rule / falsifier | Result | Decision |
|---|---|---|---|---|---|
| H1 | Semis do not inherit S&P benign first-shock base rate | Conditional first-shock near-high fwd distribution indistinguishable from S&P | Further 10%+ DD frequency within bootstrap CI of S&P → Call 5 extends | Near-high first-shock underpowered (T002); H1b SOX 40% vs SPX 24%, Fisher p=0.465 (BH 0.73) | **Inconclusive** (25–50%); Call 5 does not transfer (K002) |
| H2 | Builder–supplier spread is mean-reverting factor, not beta | Residual spread is random walk; extremes uninformative | VR≈1 and no sig. fwd spread return → seesaw is description only | CD p=0.45 (BH 0.73); fwd NW p 0.30–0.76; 63d +3.5% net 7/9 = PRIOR | Rule: description only (K004). **Reading (v3): INCONCLUSIVE** — 9 cases could not find a 3% effect |
| H3 | Crowding dominates valuation across episodes | Crowding has no incremental R² over valuation+fundamentals | Valuation incremental R² > crowding in ≥4/7 episodes → retract crowding claim | Falsifier not triggered (3/6); crowding incr ≤0 in 5/6; RW stepdown none | Falsifier not triggered. **INCONCLUSIVE** (v3; v2 said UNSUPPORTED, K003) — neither block wins within layers |
| H4 | Driver rotated Oct → Nov 2026 | Coefficient vector stable across E6 and E7 | Wald fails to reject @5% → one regime; may pool | p=**0.17** (BH **0.63**); classical F p=0.29; power about 35%; funding Shapley E6=0.011 | **FAIL TO REJECT** (v2; v1 said REJECT). One regime under the rule; unproven, not disproved |
| H5 | Pre-open L(k) forecasts 63d relative supplier performance | L(5)/L(10) uninformative OOS | OOS R²≤0 or hit≤50% → demote to commentary | Troughs=15; train=10 / OOS=5; OOS L10 N=4 | **PRIOR ONLY** — do not test; monitor ships |

## Fixture reproduction (P0)

Source vocabulary:

- **SPEC_LITERAL** — recomputed from numbers typed into the spec / `config/fixtures.yaml`; arithmetic check only; **must re-verify against ingested prices in P1** (`src.gates.p1_spec_literal`).
- **RAW_FILE** — name the file under `data/raw/`.
- **DERIVED** — state from what.

| Gate | Target | Observed | Status | Source |
|---|---|---|---|---|
| SOXX 5 Nov | −12.1% ±0.3pp | −12.15% | PASS | SPEC_LITERAL → re-verified RAW_FILE `data/processed/prices.parquet` (P1) |
| SPY 5 Nov | −4.4% ±0.2pp | −4.41% | PASS | SPEC_LITERAL → RAW_FILE prices.parquet (P1) |
| QQQ 5 Nov | −6.5% ±0.2pp | −6.49% | PASS | SPEC_LITERAL → RAW_FILE prices.parquet (P1) |
| SMH 5 Nov | −11.2% ±0.2pp | −11.21% | PASS | SPEC_LITERAL → RAW_FILE prices.parquet (P1) |
| SOXX 28 Oct→5 Nov | −24.2% | −24.19% | PASS | SPEC_LITERAL → RAW_FILE prices.parquet (P1) |
| Log-decline share before 5 Nov | 53% | 53.2% | PASS | SPEC_LITERAL → RAW_FILE prices.parquet (P1) |
| Hyperscaler EW 5 Nov | −2.98% | −2.98% | PASS | DERIVED — prices.parquet (note −3.0 SUPERSEDED as rounding) |
| Supplier EW 5 Nov | −13.53% | −13.53% | PASS | DERIVED — note −12.9 **SUPERSEDED** (neocloud layer error) |
| Spearman(5 Nov, YTD) | −0.53 (p=0.0093) | −0.53 | PASS | DERIVED — note −0.69 **SUPERSEDED / UNRECONCILED** (inputs unrecoverable); Call 3 magnitude revised |
| Spearman(5 Nov, prior 5d) | +0.62 | +0.62 | PASS | DERIVED — close 4 Nov / close 28 Oct |
| Names >20% below 52w high | 21/23 | 21/23 | PASS | DERIVED — vs trailing 252d **daily High** |

Diagnosis: [`docs/gap_diagnosis.md`](docs/gap_diagnosis.md). Old note targets retained under `superseded_cross_section_targets_6nov_note` in `config/fixtures.yaml`.

### Skipped tests (current suite)

The three D5 Spearman skips (requested accounting):

| # | Test | Reason |
|---|---|---|
| 1 | `test_spearman_ytd_gate` | D5 — YTD inputs were circular; panel quarantined |
| 2 | `test_spearman_prior5` | D5 — prior-5d inputs were circular; panel quarantined |
| 3 | `test_ai_only_spearmans` | D5 — same circular inputs; panel quarantined |

Additional skips after quarantine / P1 wiring:

| Test | Reason |
|---|---|
| `test_hyperscaler_and_supplier_ew` | D7 — name-level aggregate lacks RAW_FILE under `data/raw/` |
| `test_distance_from_high_count` | D7 — name-level 52w distances lack RAW_FILE |
| `test_p1_spec_literal_gate_against_ingested_prices` | *(armed — prices.parquet present; PASS in P1)* |

### P1 gate (mandatory)

Every **SPEC_LITERAL** row above must reproduce from `data/processed/prices.parquet` within its tolerance via `src.gates.p1_spec_literal.run_p1_spec_literal_gate`, or **P1 fails**. **P1 result: PASS** for SPEC_LITERAL; **FAIL** for supplier EW + YTD Spearmans (targets not changed).

## Open data defects

| ID | Issue | Status |
|---|---|---|
| D1 | SOXX −12.1% (IBKR) vs −12.8% (press) | OPEN — Yahoo matches IBKR −12.15%; press quote still unresolved |
| D2 | Stooq JS-challenged | OPEN — Yahoo used; Stooq cross-check skipped |
| D3 | Financial Datasets MCP needs auth; Plan tier history/burst limits | OPEN |
| D4 | MRVL/LITE all-stock deal | **CLOSED — CONFIRMED** (~2026-11-02; Seeking Alpha/WSJ/CNBC via Google News RSS); merger dummy from 2026-11-02 |
| D5 | Name-level YTD/prior5 | **RESOLVED FROM INGEST** — prior5 Spearmans PASS; **YTD Spearmans FAIL vs note** (finding) |
| D6 | Point-in-time forward P/S and P/E consensus unavailable from listed sources | OPEN — trailing multiples lagged to filing date pre-registered as DEVIATION_FROM_SPEC (FDR test T005b) |
| D7 | Name-level EW / 52w | **RESOLVED FROM INGEST** — hyperscaler EW + 21/23 PASS; **supplier EW FAIL** vs −12.9 (finding) |

## Pre-P1 revisions

Dated **2026-11-08 (Australia/Sydney)**. Original text preserved; revisions logged here before P1 ingest.

### (a) H5 trough definition

**Original:** *“L(k) = [cumulative EW supplier return − cumulative EW builder return] over the k sessions following a local trough, divided by the trailing supplier/builder beta ratio.”* — “local trough” was undefined.

**Revision (fixed now):**
- Trough day τ = a close at the lowest level of the prior 63 sessions (window [τ−62, τ]), confirmed by the next close being higher (`close[τ+1] > close[τ]`).
- L(k) starts counting **after** the confirmation close: cumulative from `close[τ+1]` to `close[τ+1+k]`.
- **Convention asserted in tests:** trough flag at τ uses closes up to τ+1 only; signal L at `asof` uses closes up to `asof−1` only (APAC / 5pm HKT).

### (b) H3 valuation block — forward multiples

**Original:** regressors include “Forward P/S, forward P/E, EV/EBITDA (the valuation block).”

**Revision:** listed sources do not provide point-in-time consensus forward multiples → **D6**. Fallback pre-registered now: **trailing** P/S, P/E, EV/EBITDA lagged to **filing date**, labelled `DEVIATION_FROM_SPEC` in every output, counted as separate FDR test **T005b**. Spec forward-multiple horse race remains the target once a PIT consensus source is wired.

### (c) H4 layer dummy

**Original:** H4 claimed “the supplier-vs-builder layer dummy dominates in November” but the H3 regressor list never estimated a layer dummy.

**Revision:** H3 regressor list now includes an explicit **layer dummy block** (builders = reference). H4’s SUR/Wald is over the full H3 vector including that block.

### (d) H2 credit regime before CRWV CDS

**Original:** conditioning on “CRWV CDS or a high-yield proxy.”

**Revision:** CRWV CDS has no history before its 2025 IPO. For **2023–2024**, regime variable is **HY OAS only** (`BAMLH0A0HYM2`). Do not splice CRWV CDS into that window. From CDS availability onward, prefer CRWV CDS and keep HY OAS as sensitivity.

### (e) Missing-data gate

**Original:** `panel.isna().mean().max() < 0.15` (global).

**Revision:** apply **NaN &lt; 15% per episode** among names that existed at episode start, and **print per-episode counts** of names that existed at episode start (survivorship quantification). Implemented in `src/panel_quality.py`.

### (f) Quarantine of fabricated name-level series (2026-11-08, later same day)

**Original:** `data/processed/nov5_cross_section.csv` held back-solved `ytd_to_4nov_pct` / `ret_prior5_pct` tagged CALIBRATED_CIRCULAR so Spearmans would PASS.

**Revision:** file deleted; no CALIBRATED values under `data/` or `config/`; `docs/reconstruction_audit.md` is the sole record; `tests/test_quarantine_calibrated.py` fails the build if `src/` reads a CALIBRATED column/file.

## H1b design (frozen before forward returns)

**Frozen:** 2026-11-08 14:16 Australia/Sydney (AEDT). Counts already logged (`outputs/exhibits/h1b_deep_dd_counts.csv`). **No forward returns have been loaded at freeze time.** Do not edit this design block after seeing forward-return results.

### State (from P2 counts)
- Rule B event; `dist_high_tm1 < −20%`; cluster day (another rule-B event in prior 126 sessions).
- De-cluster: first qualifying day per non-overlapping 63-session block.
- Fwd-eligible: not within 63 sessions of 2026-11-05. N≥8 floor → `TESTABLE_N_GE_8`.

### Primary / robustness / sensitivity
| Role | Contrast | FDR row | Inference |
|---|---|---|---|
| **Primary** | SOX vs SPX, de-clustered deep-DD events, further 10%+ drawdown within 63 sessions | **T002b** | Fisher exact (raw p logged) |
| **Robustness** | SMH, SOXX same state vs SPX rates | — | Descriptive only — **no p-values** |
| **Sensitivity** | IXIC vs SOX (same era) | **T002c** | Fisher exact; one extra FDR row |

### Bootstrap unit
Resample **bear-market episodes**, not events. An episode = a run of de-clustered events in which consecutive events are separated by **fewer than 252 sessions**. Print episode IDs before / with results.

### Decision rule (SOX own forward record — drives the book)
| SOX rate of further-10% DD within 63 sessions | Decision |
|---|---|
| **≥ 50%** | “Do not add supplier beta” stands; sizing must assume another leg |
| **≤ 25%** | Patience reading supported by sector history |
| **Between 25% and 50%** | Inconclusive; book decision rests on H2/H5 |

### Per-event report
For each fwd-eligible de-clustered event: `+21` / `+63` / `+252` close-to-close return; max further drawdown within 63 sessions (min of `close[t+j]/close[t]−1` for j=1…63). Print the full list when N&lt;20 (all H1b series currently N≤21; print SOX/SMH/SOXX/IXIC in full; SPX N=21 print in full).

### Status at freeze
T002b / T002c registered as EXPLORATORY / planned sensitivity. Forward-return module not yet executed.

## H1b results (post-freeze)

**Run:** 2026-11-08 (Australia/Sydney). Code: `src/studies/h1b_forward.py`. Exhibits: `h1b_forward_events.csv`, `h1b_episodes.csv`, `h1b_forward_summary.csv`. Design block above is immutable.

### Episode IDs (bootstrap unit)
Printed in `outputs/exhibits/h1b_episodes.csv`. Counts: SPX 14 episodes / 21 events; IXIC 7 / 10; SOX 10 / 15; SMH 8 / 9; SOXX 7 / 10.

### Further-10% DD within 63 sessions

| Series | N | n DD10 | rate | role |
|---|---:|---:|---:|---|
| SPX | 21 | 5 | 23.8% | control |
| SOX | 15 | 6 | **40.0%** | primary |
| SMH | 9 | 1 | 11.1% | robustness (no p) |
| SOXX | 10 | 3 | 30.0% | robustness (no p) |
| IXIC | 10 | 4 | 40.0% | (full sample); same-era vs SOX below |

### Tests
| ID | Contrast | Table (DD / no) | odds | raw p | status |
|---|---|---|---:|---:|---|
| **T002b** | SOX vs SPX | SOX 6/9; SPX 5/16 | 2.13 | **0.465** | RUN |
| **T002c** | IXIC vs SOX (from 1996-01-09) | IXIC 2/3; SOX 6/9 | 1.00 | **1.000** | RUN |

### SOX decision rule (drives the book)
SOX further-10% rate = **40%** → **INCONCLUSIVE** (between 25% and 50%). Book decision rests on H2/H5. “Do not add supplier beta” is neither confirmed nor overturned by H1b alone.

### Episode-level hit rates (descriptive — no new tests)
An episode “hits” if **any** de-clustered event in that episode has further-10% DD within 63 sessions.

| Series | Episode hits | note |
|---|---|---|
| SOX | **3/10** | SOX_E02 (1997–98), SOX_E03 (2000), SOX_E06 (2008) |
| SPX | **5/14** | |
| IXIC | **4/7** | |
| SMH | **1/8** | |
| SOXX | **2/7** | |

SMH/SOXX **miss the 1997–98 episode** (listing starts 2000/2001), which holds **3 of SOX’s 6** event-level further-DD hits.

### Median forward outcomes (event-level)

| Series | median +63 | median +252 | median max_dd_63 |
|---|---:|---:|---:|
| SPX | +9.6% | +19.7% | −6.7% |
| SOX | **+1.5%** | **+30.6%** | **−8.5%** |
| SMH | +19.1% | +47.2% | −6.3% |
| SOXX | +12.8% | +36.6% | −7.3% |
| IXIC | −0.1% | +11.9% | −9.0% |

### EXPLORATORY_UNTESTED (post-hoc; not in FDR family)
**Logged 2026-11-08 (Australia/Sydney).** Judgment-coded over N=10 SOX episodes. **Not a pre-registered test; do not count in FDR.**

> SOX further-drawdown hits occurred only in earnings-led downturns (1997–98, 2000, 2008), not in shock/rate-led episodes.

Candidate monitor (desk, not a test): AI-supplier forward EPS revisions over the next 4–8 weeks.

### Per-event lists
Full event-level `+21/+63/+252` and `max_dd_63` printed at run time and stored in `outputs/exhibits/h1b_forward_events.csv` (all series N≤21).

## H3 design (frozen before fundamentals load)

**Frozen:** 2026-11-08 22:15 Australia/Sydney (AEDT). **No SEC/FINRA fundamentals have been loaded at freeze time.** Do not edit this design block after seeing fundamental coverage or regression output.

### Primary model
Per-episode cross-section of **episode return** on:
- crowding **PC1**
- valuation **PC1**
- funding **PC1**
- layer dummy (builders = reference)
- log market cap

Full regressor list (mom, dist, vol, trailing multiples, funding ratios, …) = **secondary**. Report **VIFs** and **PC loadings** for every run.

### Inference
- Wild cluster bootstrap on **GICS sub-industry** clusters (Webb weights)
- Plus **episode-level** bootstrap
- Do not report naive OLS t-stats as primary inference

### Universe
H3 universe = names with **EDGAR 10-K / 10-Q or 20-F** coverage at episode start. Exclusions listed in `config/universe.yaml` with reason (kept current as coverage is measured). Survivorship: count names that existed at each episode start.

### AI exposure (0–3)
Cursor proposes; human signs off. Tag: **`JUDGMENT_CODED_POST_OUTCOME`**. Always run H3 **with and without** this regressor.

### Valuation (D6)
Trailing P/S, P/E, EV/EBITDA lagged to **filing date** only (`DEVIATION_FROM_SPEC`, FDR row **T005b**). No point-in-time forward multiples until D6 clears.

### Short interest
Attempt FINRA equity short interest history. If not available back through 2018 episode starts → **drop SI**, log `DEVIATION_FROM_SPEC`, crowding = mom / dist / vol only.

### Status at freeze
P3 coverage skeleton exists (`panel.parquet` price blocks only). Fundamentals ingest and updated coverage follow this freeze commit.


## H3 P3 ingest notes (post-freeze)

**Run:** 2026-11-08 (Australia/Sydney). Design block above unchanged.

- **Calendar:** `2026-05-25` / `2026-09-07` rows came from Yahoo **`^VIX`** printing on US equity holidays, then an outer join in `build_price_frames`. Dropped via `drop_vix_only_sessions` (no ffill). Source note in `src/features/calendar_hygiene.py`.
- **ADV regression:** broke in commit `2902f6f` (volume read from `data/raw/2026-11-08` with no equity Yahoo caches). Fixed by `resolve_yahoo_raw_dir` → `2026-11-07`. Guard: `tests/test_adv_coverage.py` (≥90% listed).
- **EDGAR:** all 45 seed names have 10-K/10-Q or 20-F in companyfacts → `h3_exclusions: []`.
- **Short interest:** FINRA biweekly CDN available from **2018-01-12** → **KEPT** (covers E1). Crowding = mom/dist/vol/SI.
- **AI exposure:** time-varying E1–E4 / E5–E7 in `config/ai_exposure.yaml`. **Signed off by Nigel, 2026-11-11.** Status `SIGNED_OFF`, tag `JUDGMENT_CODED_POST_OUTCOME`. companyfacts had no segment data — scores are judgment without segment evidence. Spearman vs layer dummy: `ai_exposure_spearman_vs_layer.csv`.
- Coverage exhibits: `h3_feature_coverage.csv`, `h3_feature_coverage_summary.csv`, `edgar_coverage_by_name.csv`, `ffill_audit_*.csv`.


## Pre-P4 revisions

**Logged:** 2026-11-11 (Australia/Melbourne). **Before any H3 regression.**

### (a) Valuation block → yields
Use **E/P, S/P, EBITDA/EV** (filing-date lagged) instead of P/E, P/S, EV/EBITDA so loss-makers stay in the cross-section. Still `DEVIATION_FROM_SPEC` / FDR **T005b** (trailing, not forward PIT). Recovered names per episode: `outputs/exhibits/valuation_yield_recovered_names.csv`.

### (b) Lease liabilities / ASC 842
Public-business-entity ASC 842 effective for fiscal years beginning after **2018-12-15**. E1 start **2018-10-01** is structurally pre-adoption for nearly all names (`asc842_lease_first_filed.csv`: lease filed by E1 for **1/45** names — MSFT early adopter). **Do not impute zero.** E1 funding PC1 built from `net_debt_ebitda` + `interest_coverage` only when lease coverage is sparse.

### (c) Missing data
- **Primary:** complete cases per episode (print N).
- **Sensitivity:** median imputation + missing-indicator dummies.
- Episodes with **N < 20** complete cases are reported but **excluded from the H3 falsifier count**.

### Repo hygiene
`data/raw/` gitignored; `data/raw_manifest.csv` holds file / sha256 / source URL / pull date.


## H3 review (P4)

**Run:** 2026-11-11 (Australia/Melbourne).

### Decision
**v3 (25 Dec 2026): INCONCLUSIVE.** The kill rule was not triggered, and the test would usually miss a moderate crowding effect in a single selloff. The v1 decision is kept below as written.

**H3 UNSUPPORTED: neither crowding nor valuation adds explanatory power within layers.**

- Falsifier not triggered (valuation beats crowding in 3/6 counted; E1 excluded).
- Crowding incremental adj-R² ≤ 0 in **5/6** counted episodes; wild-bootstrap p on crowding PC1 is 0.26–0.90 in E3–E7.
- K003: Call 3 (crowding, not valuation) not supported in multivariate panel; univariate crowding association (adj R² 0.37 E6, 0.23 E7) is absorbed by layer dummies.

### Fragility / degenerate inference
| episode | N | k | residual_df | flag | p_crowding | note |
|---|---:|---:|---:|---|---:|---|
| E1 | 8 | 10 | -3 | DEGENERATE | 0.000 | p=0.000 DEGENERATE (saturated / non-positive residual df; bootstrap mass at point estimate) |
| E2 | 21 | 10 | 10 | FRAGILE | 0.000 | p=0.000 DEGENERATE/FRAGILE (residual df small; wild-bootstrap p not reliable) |
| E3 | 28 | 11 | 16 | nan | 0.829 | nan |
| E4 | 31 | 11 | 19 | nan | 0.897 | nan |
| E5 | 35 | 11 | 23 | nan | 0.262 | nan |
| E6 | 36 | 11 | 24 | nan | 0.294 | nan |
| E7 | 36 | 11 | 24 | nan | 0.721 | nan |

E1 is **DEGENERATE** (saturated, residual df < 0, R²=1). E2 is **FRAGILE** (residual df=10). p=0.000 in E1/E2 is **DEGENERATE** — wild-bootstrap mass collapses when the fit is saturated / residual df is tiny; do not read as “highly significant”.

### EXPLORATORY (not in FDR family)
**Layer incremental adj-R²** over crowding+valuation+funding+mcap:

- E1: nan
- E2: 0.6023904360995089
- E3: 0.2806635842074383
- E4: 0.02948242442715676
- E5: 0.16840349968069335
- E6: 0.2058908956324268
- E7: 0.26913857027762633

**Shapley R² (E5–E7)** — layer dominates:

block|E5|E6|E7
crowding|0.0125|0.1444|0.0916
funding|0.0374|0.011|0.0229
layer|0.3558|0.4096|0.4029
mcap|0.0091|0.0936|0.127
valuation|0.0092|0.024|0.0337


episode        E5      E6      E7
block                            
crowding   0.0125  0.1444  0.0916
funding    0.0374  0.0110  0.0229
layer      0.3558  0.4096  0.4029
mcap       0.0091  0.0936  0.1270
valuation  0.0092  0.0240  0.0337

**Crowding PC1 orientation:** vol and SI loadings flip to the **same sign as momentum** in E2/E3; elsewhere they load opposite mom/dist (risk-off / crowded-short axis). See `h3_pc1_orientation.csv`.

episode  load_vol   load_si  load_mom  load_dist  vol_si_same_sign_as_mom
     E1 -0.475711 -0.383047  0.517984   0.598888                    False
     E2  0.611297  0.427963  0.620089   0.242184                     True
     E3  0.392103  0.453276  0.682990   0.417518                     True
     E4 -0.552985 -0.464413  0.471612   0.506073                    False
     E5 -0.495232 -0.534399  0.227024   0.646238                    False
     E6 -0.438942 -0.468303  0.504482   0.577511                    False
     E7 -0.503068 -0.481749  0.455512   0.554392                    False

**E6/E7 primary vs secondary** (`h3_e6_e7_primary_vs_secondary.csv`):

episode          model  n_complete   adj_r2  coef_crowding_pc1  coef_valuation_pc1  p_crowding_pc1  p_valuation_pc1  coef_prior_63d  coef_dist_252d  coef_vol_21d   coef_si   coef_ep   coef_sp  coef_ebitda_ev
     E6    primary_pc1          36 0.537102           0.014692           -0.007451        0.264264         0.428428             NaN             NaN           NaN       NaN       NaN       NaN             NaN
     E6 secondary_full          36 0.793734                NaN                 NaN             NaN              NaN       -0.020991       -0.058803     -0.474769 -0.783915 -0.839723 -0.232733       -0.492871
     E7    primary_pc1          36 0.530459           0.009786            0.013443        0.754755         0.436436             NaN             NaN           NaN       NaN       NaN       NaN             NaN
     E7 secondary_full          36 0.730944                NaN                 NaN             NaN              NaN       -0.323699        0.168495     -0.284948 -0.180097 -0.969342  0.125002       -0.644232


## H4 results (v2): the rotation is unproven, not disproved

**Run:** 2026-12-24. Replaces the v1 inference of 2026-11-11, which is frozen in [`versions/v1/RESULTS.md`](versions/v1/RESULTS.md). What was wrong, and the deviation it caused, are in [`REVISIONS.md`](REVISIONS.md). Data, design and coefficients are unchanged; only the test changed.

### Status
- **Primary:** stacked E6+E7, H3 primary slopes + slope×E7, cluster by **name** (G=36), 11 interactions tested jointly. Intercepts and episode levels free. `log_mkt_cap` centered and scaled.
- **Inference (v2):** null-imposed, studentised wild cluster bootstrap (Webb weights, 9,999 draws, CR1 covariance recomputed in every draw).
- Prior separate-episode GICS-cluster Wald: **FROZEN TEST INVALID** (numerically degenerate). Several layer dummies nest in one GICS sub-industry (**3/8** layers; `h4_layer_gics_nesting.csv`).
- Post-hoc 4-df core Wald (p≈0.012): **DEVIATION_FROM_SPEC / EXPLORATORY**. It uses the same kind of chi-square reference that over-rejects below; it does not carry the decision.

### Primary Wald

| | v1 (invalid) | v2 |
|---|---:|---:|
| Wald statistic | 39.51 | 26.71 |
| p | &lt;0.001 (0 of 999) | **0.17** (1,721 of 9,999) |
| BH p (11 tests, q=0.10) | 0.011 | **0.63** |
| Decision at 5% | reject | **fail to reject** |

- Cross-check: a classical F test gives F(11, 48)=1.23, **p=0.29**.
- The v1 "CR2 check" (p=0.005) was CR1 with a chi-square reference. It over-rejects too, so it no longer counts as support.
- **Decision (pre-registered falsifier):** H4 does not reject at 5%, so E6 and E7 are treated as **one regime**. No pooled model was run in this revision.

### How far to trust this

Share of simulated runs that reject at 5%, on the real 72 × 24 design with 36 clusters (1,000 runs each, `h4_size_power.json`):

| Simulated truth | v1 bootstrap | CR1 chi-square ("CR2" in v1) | v2 test |
|---|---:|---:|---:|
| No rotation, normal noise | **78.9%** | 51.3% | **5.8%** |
| No rotation, same-name noise correlated 0.5 | 78.5% | 44.1% | 4.6% |
| No rotation, fat tails (t5) | 76.8% | 42.6% | 4.5% |
| No rotation, noise differs by layer | 81.0% | 48.9% | 6.8% |
| No rotation, but each layer shares a surprise shock (0.5 sd) | 96.2% | 80.2% | **22.5%** |
| Rotation exactly as large as estimated | 99.1% | 91.2% | **34.9%** |

- **Low power:** if the estimated rotation were real, this test would find it only about **35%** of the time. A non-rejection is weak evidence of stability.
- **Limit:** if names in the same layer share a surprise shock, even the v2 test gives false alarms in about **22%** of runs, because it clusters by name and not by layer. That bias runs toward finding a rotation, and the test still did not find one.

### What this does to outcome #2
- **Outcome #2 is not triggered.** It needed H4 to reject stability. The v1 reading, that the profit pool moved toward builders, is **withdrawn**: unproven, not disproved.
- The pre-registered alternative **"funding dominates October" is NOT supported** (funding Shapley E6 = **0.011**). Unchanged.

### Slope × E7 interactions (null-imposed bootstrap p, Holm over 11)

| interaction | coef | p | p_holm |
|---|---:|---:|---:|
| crowding_pc1:e7 | −0.0049 | 0.879 | 1.000 |
| valuation_pc1:e7 | 0.0209 | 0.216 | 1.000 |
| funding_pc1:e7 | 0.0282 | 0.204 | 1.000 |
| log_mkt_cap:e7 | 0.0609 | 0.302 | 1.000 |
| layer_compute_semis:e7 | −0.1131 | 0.030 | 0.333 |
| layer_memory_storage:e7 | −0.0236 | 0.865 | 1.000 |
| layer_neoclouds:e7 | 0.1706 | 0.172 | 1.000 |
| layer_non_ai_control:e7 | −0.0483 | 0.716 | 1.000 |
| layer_optics_networking:e7 | −0.0297 | 0.777 | 1.000 |
| layer_power_cooling:e7 | 0.0185 | 0.813 | 1.000 |
| layer_semicap:e7 | 0.0322 | 0.581 | 1.000 |

No interaction survives Holm at 5%. The largest single move is compute semis (raw p=0.030, Holm p=0.33). `fig06` shows CR1 intervals, which are descriptive and too narrow on this design.

### Robustness (EXPLORATORY)

| Check | Joint p, v1 (invalid) | Joint p, v2 | Rejects at 5%? | compute_semis:e7 coef (p, v2) |
|---|---:|---:|---|---|
| (a) ORCL coded as neocloud (spec dual-code) | &lt;0.001 | **0.34** | no | −0.141 (0.017) |
| (b) Within-episode z-scored returns | &lt;0.001 | **0.13** | no | −0.690 (0.121) |

Logged as `H4_ROBUST_ORCL_NEOCLOUD` / `H4_ROBUST_ZSCORE_RETURNS` in `tests_run.csv`. The v1 primary row is kept as `H4_WALD_E6_E7_V1` (SUPERSEDED, outside the BH family).

### Descriptive: layer Shapley is not November-specific
Layer Shapley R² dominates in **all three** AI episodes (E5 **0.36**, E6 **0.41**, E7 **0.40**), so layer dominance alone is not November-specific.

### Does the same fault touch H3? No conclusion changes
H3 quotes p-values from `wild_cluster_bootstrap`, which also does not impose the null (its docstring said it did; corrected in v2). Recomputed with the v2 test (`h3_pvalue_check.csv`):
- **E3 to E7:** crowding p is **0.28 to 0.88** (v1: 0.26 to 0.90) and valuation p is **0.36 to 0.93** (v1: 0.29 to 0.88). Nothing reaches 5%, and no block survives Romano-Wolf.
- **E2:** the flagged p=0.000 values become **0.03** (crowding) and **0.009** (valuation). E2 has 10 residual df and 10 clusters, was already marked FRAGILE, and is outside the Romano-Wolf set. E1 is saturated and cannot be tested.
- The H3 falsifier uses adjusted R², not p-values. **K003 stands.** (v3: relabelled inconclusive, for a different reason.)

Exhibits: `h4_wald_summary.json`, `h4_slope_interactions_ci.csv`, `h4_stacked_coefficients.csv`, `h4_layer_gics_nesting.csv`, `h4_robustness.json`, `h4_size_power.json`, `h3_pvalue_check.csv`.

## H2 design (frozen before forward returns)

**Frozen:** 2026-11-12 (Australia/Melbourne). **No forward returns have been loaded at freeze time.** Do not edit this design block after seeing forward-return results.

### Construction (already run)
- Sample: 2023-01-01 → present. EW builders vs EW AI-chain suppliers (exclude `non_ai_control`).
- Beta-neutral residual vs SPY (trailing 126d OLS with intercept); spread = supplier residual − builder residual.
- −2.5σ events: rolling mean/sd of spread **end at t−1** (shift 1), matching H1 rule B.
- Regime: HY OAS (`BAMLH0A0HYM2`) above/below lagged 126d median. FRED HY OAS history starts **2023-11-07**; events before the 126d warm-up are **unclassified**.

### Forward design (frozen now)
- **De-cluster:** first event per non-overlapping **21-session** block (on the trading calendar).
- **Primary:** pooled forward spread return at **5 / 21 / 63** sessions (sum of residual spread over t+1…t+h). Report hit rate and median. Inference: **Newey–West** (lag = horizon) and block bootstrap. **Mean reversion = positive** forward spread return.
- **Regime split** (HY OAS above/below lagged 126d median) = **PRIOR ONLY** if either cell has **N &lt; 8**.
- Report all forward results **net of 30bp round-trip cost**.

### Status at freeze
VR (hetero-robust z*) + Chow–Denning + causal event counts + Nov 4/5 exploratory decomp are run. Forward module not yet executed.

---

## H2 results (P5) — VR, events, exploratory (pre-forward)

**Run:** 2026-11-12 (Australia/Melbourne). Forward block below filled only after freeze commit.

### Variance ratio (Lo–MacKinlay, hetero-robust z*)

| q | VR | z* | p* | z_homo (audit) | p_homo (audit) |
|---:|---:|---:|---:|---:|---:|
| 2 | 0.990 | −0.22 | 0.828 | −0.30 | 0.762 |
| 5 | 0.891 | −1.11 | 0.267 | −1.54 | 0.123 |
| 10 | 0.786 | −1.43 | 0.152 | −1.97 | 0.049 |
| 21 | 0.669 | −1.49 | 0.137 | −2.01 | 0.044 |

**Chow–Denning** joint (q = 2,5,10,21): CD = **1.49**, SMM p = **0.446** — do not reject VR=1 jointly at 5%. Homoskedastic z inflated significance; hetero-robust does not. Each q is its own `tests_run` row (`H2_VR_q2`…`H2_VR_q21`) plus `H2_CHOW_DENNING`.

### −2.5σ event counts (causal σ through t−1)

| Regime | N events |
|---|---:|
| HY_OAS_above_median | 7 |
| HY_OAS_below_median | 6 |
| Unclassified (HY OAS median warm-up) | 1 |

Total raw events: **14**; classified: **13**. Includes **2026-11-04**.

### EXPLORATORY (not in FDR family) — 4 Nov / 5 Nov 2026 beta decomposition

| date | builder β | supplier β | builder resid | supplier resid | spread | z | H2 event? |
|---|---:|---:|---:|---:|---:|---:|:---:|
| 2026-11-04 (day after midterm) | 1.40 | 3.39 | +0.012 | −0.118 | −0.130 | **−3.81** | **yes** |
| 2026-11-05 | 1.43 | 3.14 | +0.030 | +0.004 | −0.025 | **−0.59** | **no** |

**5 Nov is not an H2 event** (causal z = −0.59 ≫ −2.5). **4 Nov is** (z = −3.81). Exhibit: `h2_nov4_nov5_beta_decomp.csv`.

## H2 results (P5) — forward returns (post-freeze)

**Run:** 2026-11-12 (Australia/Melbourne). Design block above is immutable. Code: `src/studies/h2_spread_factor.py --forwards`.

### De-cluster
14 raw −2.5σ events → **10** after first-per-21-session block. **2026-11-04** is kept as an event but has no complete +5/+21/+63 window (sample ends 2026-11-05) → pooled N=**9** for all horizons.

### Primary — pooled forward spread return (net 30bp round-trip)

| h | N | mean_net | median_net | hit rate | NW SE | t_NW | p_NW | p_block_boot |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 9 | +0.006 | +0.007 | 67% | 0.0098 | 0.61 | 0.542 | 0.718 |
| 21 | 9 | −0.011 | +0.016 | 56% | 0.0370 | −0.30 | 0.765 | 0.800 |
| 63 | 9 | +0.035 | +0.038 | 78% | 0.0344 | 1.03 | 0.305 | 0.472 |

No horizon rejects mean=0 at 5% (NW or block bootstrap). Hit rates &gt;50% but underpowered (N=9).

### Regime split — PRIOR ONLY (both cells N &lt; 8)

| Regime | N (fwd-eligible) |
|---|---:|
| HY_OAS_above_median | 3 |
| HY_OAS_below_median | 5 |

Logged as PRIOR ONLY; not used for the H2 decision. Exhibit: `h2_forward_summary.csv`.

### Decision
**v3 (25 Dec 2026): INCONCLUSIVE.** Nine cases could not have found a 3% effect. The v1 decision is kept below as written.

- VR (hetero-robust) + Chow–Denning: **fail to reject** VR=1 jointly (CD p=0.45).
- Forward pooled: **no significant** positive mean-reversion net of 30bp at 5/21/63.
- **K004:** Builder–supplier spread is **not** a mean-reverting factor. Seesaw is description, not signal.
- **PRIOR (not a finding):** 63d mean_net +3.5%, hit 7/9 — point estimate only; do not cite as evidence.
- **Outcome #1 cannot trigger** (required H2). Call 2’s directional description still stands.

## Could the tests have found it? (v3, 25 Dec 2026)

Descriptive, run after the results were known, by `src/kill_power_check.py` (output: `kill_power_check.json`). It re-runs no pre-registered test. **The smallest effects that matter were chosen after the results were known.**

**H2, see-saw.** Smallest effect that matters: **3%** net over 63 days, well above the 0.30% cost.

| | Value |
|---|---|
| Net 63-day return after a sharp split | +3.5% on average (9 cases, 7 positive) |
| 90% range | **-5.5% to +12.6%** |
| Chance of finding a 3% effect | **25%** |
| Effect needed for an 80% chance | about 13% |

- **25% is generous.** With no effect planted, this test still raises a false alarm 10% of the time, not 5%.
- **What it means.** The see-saw is unproven. A useful effect, a zero effect and a loss all sit inside the range.

**H3, crowding.** Smallest effect that matters: crowding explains **5 more points** of the differences between stocks.

| Selloff | Stocks | Chance of finding it |
|---|---:|---:|
| E3 | 28 | 41% |
| E4 | 31 | **32%** |
| E5 | 35 | 42% |
| E6 | 36 | **70%** |
| E7 | 36 | 69% |

- **The kill rule was not triggered.** It needed valuation to beat crowding in 4 of 7 selloffs. Valuation won 3 of the 6 counted. The study's own output file says "FAIL TO REJECT crowding claim on falsifier".
- **Evidence against crowding, for balance.** Pooling the five selloffs would find an effect this size about 96% of the time, and shows nothing (p 0.85). That pooled test was thought of afterwards, so it leans against the idea but cannot kill it.
- **Limits.** The chances assume normal, independent errors, so the true ones are probably lower.

Kill basis: ud-flush-or-regime-h2-seesaw | smallest effect that matters 3% net over 63 days | 90% range -5.5% to +12.6% | chance of finding it 25%
Kill basis: ud-flush-or-regime-h3-crowding | smallest effect that matters 5 more points of the differences between stocks explained | 90% range n/a (no range was computed) | chance of finding it 32% to 70% in any one selloff
Kill basis: ud-flush-or-regime-supplier-drop-corrected | fact

Exhibits: `h2_forward_events.csv`, `h2_forward_summary.csv`, `h2_forward_meta.json`, `h2_variance_ratio.csv`, `h2_chow_denning.json`, `h2_events_m2p5sigma.csv`, `h2_nov4_nov5_beta_decomp.csv`.

## P7 — FDR (final)

**Run:** 2026-11-12 (Australia/Melbourne); rerun 2026-12-24 after the H4 correction (v2). `src/p7_fdr_and_exhibits.py`.

Benjamini–Hochberg **q=0.10** over the pre-registered family in `tests_run.csv`. Rows without numeric p (NOT_RUN, underpowered, PRIOR_ONLY, gates) listed with reason. Exploratory / DEVIATION / robustness rows in a **separate** table, unadjusted.

| Family | N | With p | BH rejects @ q=0.10 |
|---|---:|---:|---:|
| Pre-registered | (see csv) | 11 | **0** (v1: 1, `H4_WALD_E6_E7`; now BH p=0.63) |
| Exploratory / deviation | (see csv) | — | not adjusted |

**Romano–Wolf** stepdown on H3 crowding/valuation PC1 wild-bootstrap p-values (E3–E7): no test survives multiplicity (`p7_romano_wolf_h3_blocks.csv`).

Exhibits: 14 house-style charts (`fig01`–`fig14`), each captioned with method tag; judgment charts use a distinct brown.

### Monitor refresh (does not touch study results)

- Study pin: `data/processed/study_pin.json` → **2026-11-05** (asserted by `tests/test_study_pin.py`).
- Monitor snapshot: `data/processed/monitor_snapshots/2026-11-10/` (latest US close available at pull).
- DESCRIPTIVE: 5 Nov cum-spread trough **confirmed 6 Nov**; L(5) not yet available; supplier cum +7.0% vs builder +2.4% through 10 Nov since confirmation; daily spread z in `h5_monitor_descriptive_since_nov5.csv`. **H5 untested.**

## H5 design / counts (P6) — stop before testing

**Run:** 2026-11-12 (Australia/Melbourne). Counts + monitor only.

### Trough rule
63d low on **cumulative supplier−builder EW return spread** from 2023-01-01, confirmed by next close up. L(k) after confirmation close; signal uses closes through asof−1 only.

### Walk-forward split (frozen)
- Train: confirmation date **&lt; 2025-01-01**
- OOS: confirmation date **≥ 2025-01-01**
- Power floor: OOS troughs with complete L(10) **N ≥ 8**

### Counts
| | N |
|---|---:|
| Total confirmed troughs | 15 |
| L(5) complete | 15 |
| L(10) complete | 14 |
| Train / OOS | 10 / 5 |
| Train L10 / OOS L10 | 10 / **4** |

**Decision: H5 PRIOR ONLY** — OOS L10 N=4 &lt; 8; **do not test.** Full trough list with L(5)/L(10): `h5_trough_list.csv`.

### Daily monitor (spec deliverable 5)
`python -m src.monitor.daily_desk` — from prior US close, before 5pm HKT: L(5), L(10), trough status, beta-neutral spread z. Latest (prior close 2026-11-05): L5=−0.025, L10 incomplete for latest trough; spread z=−0.59; prior close is a 63d low on cum spread (confirmation pending). Exhibit: `h5_daily_monitor.json`.

