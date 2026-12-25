# Revisions: Fed path vs term premium

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULTS.md` and `NOTE.md` are always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-11-19, live check added 2026-12-14 | n/a (first issue) | n/a | First issue | n/a -> H1, H3, H4a, H4b, H5a **killed**; H2, H5b prior only | D1 and D2, in `PREREG.md` |
| v2 | 2026-12-25 | Research desk check of every killed finding, relayed by Nigel | H1, H4a and H5a were filed as killed although the two standard models disagree on all three | `src/kill_power_check.py` and `out/kill_power_check.json` added; labels changed in RESULTS, NOTE, README, FINDINGS and the kill log; NOTE retitled. No published number, p-value or test changed. **The smallest effects that matter for H4a (20bp per unit of log oil) and H5a (0.20) were chosen after the results were known**; H1 uses the study's own bar | **H1 killed -> INCONCLUSIVE. H4a killed -> INCONCLUSIVE. H5a killed -> INCONCLUSIVE.** H3 and H4b stay killed; H2 and H5b stay prior only | **D3**, below |

## D3: the deviation (25 Dec 2026)

- **Pre-registered:** H1 is "path driven" if both models are below half. H4a is killed if t < 2 or it fails BH. H5a is killed if it fails BH. All three rules returned those results, and they are kept.
- **What v2 does:** reports a second reading beside each rule. The ledger verdict follows the reading.
- **Why:** the rules look only at the main model (H4a, H5a) or only at which side of half each model falls (H1). They ignore how far the models disagree.
- **Direction:** all three labels move toward "not known". Neither oil nor Fed days is supported, and the term premium is not shown to be more than half of the rise.

## Reproduction

Checked before anything was changed, from `data/raw/` with the study's own code. All of the desk's figures match: shares of -3% and 46.5%, 3.1bp short of half, 462 date pairs, and the ranges and chances for H4a and H5a.

## Not updated

- **`NOTE.docx`** is the Word copy of the first issue (20 Nov 2026). It never had the December live check and still says killed. Use `NOTE.md`.
- **`exports/hypotheses/S4-T1.yaml` to `S4-T3.yaml`** carry the v1 reading in their `notes` field ("a policy-path and real-rate repricing"). Their claims and triggers are not affected.
- **`out/tests_run.csv`** keeps the rule results.

## Challenges that did not change the result

- **2026-12-25, research desk check of every killed finding:** the `Kill basis:` line was missing and has been added. No number, rule or verdict changes.
