# Revisions: flush or regime

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULTS.md` is always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-11-12 | n/a (first issue, tag `flush-or-regime-v1`) | n/a | First issue | n/a -> H1 inconclusive, H2 killed (K004), H3 unsupported (K003), **H4 REJECT, outcome #2 triggered**, H5 prior only | See RESULTS.md (D6 trailing multiples, H4 GICS-cluster run void) |
| v2 | 2026-12-24 | Research desk check, relayed by Nigel | The H4 bootstrap did not impose the null, compared every draw with one fixed covariance matrix, and its "CR2" check was CR1 | H4 and its two robustness checks rerun with a null-imposed, studentised wild cluster bootstrap; BH rerun; outcome #2, README, RESULTS, FINDINGS, the 6 Nov addendum and exhibits 6 and 12 updated; `cr2_sandwich` renamed `cr1_sandwich`; `wild_cluster_bootstrap` docstring corrected | **H4 REJECT -> FAIL TO REJECT (unproven, not disproved)**; **outcome #2 triggered -> not triggered**. H1, H2, H3 and H5 unchanged | **D-H4-1**, below |
| v3 | 2026-12-25 | Research desk check of every killed finding, relayed by Nigel | H2 and H3 were filed as killed by tests that could not have found a useful effect. H3's own kill rule was never triggered | `src/kill_power_check.py` and `kill_power_check.json` added; labels changed in RESULTS, README, FINDINGS, the 6 Nov addendum, the kill log and exhibits 9, 12 and 13. No published number, p-value or test changed. **The smallest effects that matter (3% net over 63 days; 5 points of R-squared) were chosen after the results were known** | **H2 killed (K004) -> INCONCLUSIVE. H3 unsupported (K003, filed as killed) -> INCONCLUSIVE.** Outcome #1 dead -> not triggered. H1, H4 and H5 unchanged | **D-v3-1**, below |

## v2 in numbers

| | v1 | v2 |
|---|---:|---:|
| H4 Wald statistic | 39.51 | 26.71 |
| H4 p | <0.001 (0 of 999) | **0.17** (1,721 of 9,999) |
| H4 BH p (11 tests) | 0.011 | **0.63** |
| BH rejections at q=0.10 | 1 | **0** |
| Robustness, ORCL as neocloud: p | <0.001 | **0.34** |
| Robustness, z-scored returns: p | <0.001 | **0.13** |
| False-positive rate at 5% on this design | **78.9%** | **5.8%** |

The BH p-values of `H2_VR_q10` and `H2_VR_q21` move from 0.558 to 0.631 because the family is ranked again. Neither was close to rejecting.

**The problem was reproduced before anything was changed.** The desk's scripts, run on the v1 code, gave the published Wald statistics exactly (39.51 and 26.71), a v1 rejection rate of 80% to 82% with no rotation in the data, and a corrected p of 0.16. The study's own version of that check is `src/h4_size_power_check.py`. The two corrected p-values (0.16 and 0.17) differ only by random draws.

## D-H4-1: the deviation

- **Pre-registered:** a Wald test on coefficient equality; fail to reject at 5% means one regime. The study then fixed the reference distribution as a Webb wild cluster bootstrap by name.
- **What v1 ran:** a bootstrap that resampled around the estimated coefficients and measured every draw against one fixed covariance matrix. With 72 rows, 24 parameters and 36 clusters this rejects far too often.
- **What v2 runs:** the same hypothesis, data, design, clusters, weights and 5% rule. The bootstrap now builds each draw with the 11 interactions set to zero and recomputes the CR1 covariance per draw. Draws go from 999 to 9,999, to cut simulation noise in p.
- **Chosen after the v1 result was known.** The choice rests on the false-positive rate, not on the p-value: the replacement is the version that holds its 5% rate on this design, and a test in `tests/test_h4_inference.py` now checks that.
- **Not fixed:** clustering is by name. If names in a layer share a surprise shock, the v2 test gives false alarms in about 22% of runs.

## D-v3-1: the deviation (25 Dec 2026)

- **H2, pre-registered:** variance ratio near 1 and no significant forward return means "seesaw is description only". That rule result is kept. The ledger verdict now follows the reading: 9 cases find a 3% effect 25% of the time.
- **H3, pre-registered:** retract the crowding claim if valuation beats crowding in at least 4 of 7 selloffs. It did so in 3 of 6, so the rule never fired. v1 filed it as killed anyway.
- **Direction:** both labels move toward "not known". Neither idea is supported.
- **Reproduced before anything was changed.** Range -5.5% to +12.6% and chances of 25% (H2) and 32% to 70% (H3), from the study's own exhibits. All match the desk's figures.
- **Later citations.** `studies/2026-12-capex-who-gets-paid/PREREG.md` cites H2 as "do not reliably reverse". That file is locked; a dated note is in that study's README.

## Does it touch anything else?

- **H3: no conclusion changes.** Its percentile p-values come from a bootstrap with the same missing null. Recomputed (`outputs/exhibits/h3_pvalue_check.csv`), no crowding or valuation p in E3 to E7 falls below 0.28, and K003 rests on adjusted R². The published H3 exhibits are left as issued.
- **H1, H2, H5:** do not use this bootstrap.

## Challenges that did not change the result

- **2026-12-25, research desk check:** the unrestricted bootstrap in `core/stats/wild_cluster_bootstrap.py` still returned a key called `p`, which invites use as a test. Renamed `p_descriptive_not_a_test`, and `src/h3_panel_regression.py` updated to match. No number, exhibit or verdict changes.
- **2026-12-25, research desk check of every killed finding:** the `Kill basis:` line was missing and has been added. No number, rule or verdict changes.
