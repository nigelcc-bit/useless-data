# Revisions: Nasdaq death cross

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULT.md` is always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-12-17 | n/a (first issue) | n/a | First issue | n/a -> **P2 SUPPORTED** | D1, in `PREREG.md` |
| v2 | 2026-12-25 | Research desk check, relayed by Nigel | The plan gave SUPPORTED to any non-rejection, and the test cannot see a moderate gap | `power_check.py` and `outputs/power_*` added; reading, conclusion and FINDINGS changed. No published number, p-value or test changed | P2 rule: SUPPORTED -> SUPPORTED (unchanged). **Reading and ledger verdict: SUPPORTED -> INCONCLUSIVE** | **D2**, below |
| v3 | 2026-12-25 | Research desk check of every killed finding, relayed by Nigel | P3 (rising against falling 200-day average) was filed as killed on 17 against 8 cases | `kill_power_check.py` and `outputs/kill_power_check.json` added; ledger label of P3 changed. No published number or test changed. **The smallest effect that matters (5 points over six months) was chosen after the result was known** | **P3 ledger verdict: killed -> INCONCLUSIVE.** P2, P4 and P5 unchanged | **D3**, below |

## D2: the deviation (25 Dec 2026)

- **Pre-registered:** P2 is SUPPORTED if none of the three NDX-21 horizons is significant.
- **What v2 does:** keeps that label and reports a second reading beside it. The ledger verdict follows the reading.
- **Why:** a non-rejection supports "no difference" only if the test would have seen a difference. Here a 10-point one-year gap is flagged about 29% of the time.
- **Chosen after the result was known.** It moves the label toward "not known", not toward either camp.

## D3: the deviation (25 Dec 2026)

- **Pre-registered:** P3 has no kill label of its own. `RESULT.md` reported "direction OPPOSITE to expected; not significant", and the ledger filed that as killed.
- **v3:** the ledger says inconclusive. A 5-point gap would be found about 15% of the time.
- **Reproduced before anything was changed**, from `outputs/events.csv`. The range matches the desk's exactly (-20.0 to +12.5). The chance is **15.4%** here against the desk's **16%**. That gap is simulation noise: the desk used 10,000 draws, and 40 repeats at that size run from 14.1% to 16.5%. This study uses 40,000 draws and quotes its own figure.

## Reproduction (v2)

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
