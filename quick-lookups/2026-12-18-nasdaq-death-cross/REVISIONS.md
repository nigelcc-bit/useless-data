# Revisions: Nasdaq death cross

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULT.md` is always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-12-17 | n/a (first issue) | n/a | First issue | n/a -> **P2 SUPPORTED** | D1, in `PREREG.md` |
| v2 | 2026-12-25 | Research desk check, relayed by Nigel | The plan gave SUPPORTED to any non-rejection, and the test cannot see a moderate gap | `power_check.py` and `outputs/power_*` added; reading, conclusion and FINDINGS changed. No published number, p-value or test changed | P2 rule: SUPPORTED -> SUPPORTED (unchanged). **Reading and ledger verdict: SUPPORTED -> INCONCLUSIVE** | **D2**, below |

## D2: the deviation (25 Dec 2026)

- **Pre-registered:** P2 is SUPPORTED if none of the three NDX-21 horizons is significant.
- **What v2 does:** keeps that label and reports a second reading beside it. The ledger verdict follows the reading.
- **Why:** a non-rejection supports "no difference" only if the test would have seen a difference. Here a 10-point one-year gap is flagged about 29% of the time.
- **Chosen after the result was known.** It moves the label toward "not known", not toward either camp.

## Reproduction

Checked before anything was changed. The desk's scripts did not arrive with the request, so the check was written from its description.

| | Desk | This study (`power_check.py`) |
|---|---|---|
| Published gaps and p-values | exact | exact (asserted in the script) |
| False alarms, 400 paths | 3.0% | 3.5% |
| Flagged at 5 / 10 / 15 / 20 points | 8% / 25% / 57% / 88% | 8% / 29% / 63% / 89% |
| One-year gap, 90% range | -8.5 to +12.1 | -8.3 to +12.3 |

The differences are within simulation noise.

## Challenges that did not change the result

- None logged.
