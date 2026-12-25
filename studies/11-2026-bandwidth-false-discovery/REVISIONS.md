# Revisions: bandwidth and false discovery

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-11-17 | n/a (first issue) | n/a | First issue; `README.md` is the result file | n/a -> H1 supported, H2 supported | See `PREREG.md`, "Deviations" |

## Challenges that did not change the result

- **2026-12-25, research desk check:** the deviation's stated reason, that the 5% pocket "dominates the bandwidth effect", is contradicted by the 500-run grid (`out/synthetic_null_grid.csv`). The 5% row shows the same effect: the share of t > 3 falls from 5.6% at 0.25x to 0.0% at 4x, and of t > 2 from 45.6% to 3.6%. The first test missed it because 50 datasets were too few (2% is 1 dataset in 50). The wider grid is still valid and no verdict changes.
- **2026-12-25, research desk check of every killed finding:** the `Kill basis:` line was missing and has been added. No number, rule or verdict changes.
