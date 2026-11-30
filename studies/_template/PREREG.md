# PREREG: <title>

**Date frozen:** <D Mon YYYY> (lock with `python scripts/prereg.py lock <study_dir>` and commit the lock on its own, before computing anything).

**Governing rules:** see repository root `RESEARCH_PROTOCOL.md`.

## Question

> One sentence.

## Hypotheses

| ID | Claim | Test | Kill condition |
|---|---|---|---|
| H1 | | | |
| H2 | | | |

## Data

Sources, sample period, universe, and what is fixed in `config/fixtures.yaml`.

## Decision rules

Thresholds, windows and verdict rules, frozen here before the tests that use them run.

## Test family and correction

Which tests form the family, and the correction (Benjamini-Hochberg at q = 0.10 unless stated).

## Revisions

Add dated revisions below; never edit text above. Run `python scripts/prereg.py amend <dir>` after each one.
