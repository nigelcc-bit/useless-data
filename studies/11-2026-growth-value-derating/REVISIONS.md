# Revisions: Growth-Value de-rating

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULTS.md` is always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-11-28 | n/a (first issue) | n/a | First issue; confidence cut from 60% to 50% the same day | n/a -> P1 **earnings-driven**, E **killed**, A **killed**, **B supported** | See RESULTS.md, "Deviations from pre-registration" |
| v2 | 2026-12-25 | Research desk check, relayed by Nigel | B was filed as supported although section 9 said the rule "cannot separate" it from heavy real investment; the note that the fall is mechanical from capex | Reading of B; three-way split of the 21.1-point fall; correction to the capex note; start-date caveats on Phase 1; `src/v2_checks.py` and two outputs added. No published number or rule changed | B rule: supported -> supported (unchanged). **B reading and ledger verdict: supported -> INCONCLUSIVE**, confidence 50% unchanged. P1, E, A and the crossing unchanged | **D-v2-1**, below |
| v3 | 2026-12-25 | Research desk check of every killed finding, relayed by Nigel | A was killed on the same cash measure that v2 found cannot separate the two readings | Reading of A added; the ledger, README and kill log follow it. No number or rule changed, nothing re-run. **Judged after the results were known; the 10-point limit is the study's own** | A rule: killed -> killed (unchanged). **A reading and ledger verdict: killed -> INCONCLUSIVE.** B, P1, E and the crossing unchanged | **D-v3-1**, below |

## D-v2-1: the deviation (25 Dec 2026)

- **Pre-registered:** B is supported if (OCF - capex - SBC) / net income falls more than 15 points and capex / depreciation is above 2.0.
- **What v2 does:** keeps that result and reports a second reading beside it. The ledger verdict follows the reading.
- **Why:** the rule fires on capex dollars alone (-46.0 points with profit held still), so passing it does not identify inflated earnings.
- **Chosen after the result was known.** It moves the label toward "not known".

## D-v3-1: the deviation (25 Dec 2026)

- **Pre-registered:** A needs (OCF - capex - SBC) / net income to fall by no more than 10 points. It fell 21.1, so the rule returns "not A". That is kept.
- **v3:** reports a second reading, and the ledger verdict follows it. Capex accounts for 12.4 of the 21.1 points, and capex says nothing about whether earnings are backed by cash.
- **Reproduced:** 8.7 and 15.3 points follow from `outputs/v2_cash_split.csv`, which v2 rebuilt from the study's data.

## Reproduction (v2)

Checked before anything was changed. The desk's scripts did not arrive with the request, so the check was written from its description.
- **Exact:** -21.1 points; -17.2 to -26.5 when one company is dropped; split of -12.4, -10.3 and +1.6; 4 of 86 start weeks; 23% to 116%.
- **Two definitions the desk note left out:** "only capex changing" means the capex-to-profit ratio, not capex dollars; and the 86 start weeks are those with a fall of at least 20 log points, out of 99.

## Flagged in v2, changed in v3

- **`ud-growth-value-derating-cash-backed-catch-up` (killed)** rests on the same cash measure. Its kill is a statement about that measure falling, which stands. It should not be read as proof that earnings are inflated.

## Challenges that did not change the result

- **2026-12-25, research desk check of every killed finding:** the `Kill basis:` line was missing and has been added. No number, rule or verdict changes.
