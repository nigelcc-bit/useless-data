# Revisions: Thanksgiving week and drawdown at entry

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULT.md` is always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-11-26, 2026 outcome added 2026-12-14 | n/a (first issue) | n/a | First issue | n/a -> C1 **weak**, C2 **killed**, C3 **inconclusive**, C4 **weak** | D1 to D3, in `RESULT.md` |
| v2 | 2026-12-25 | Research desk check of every killed finding, relayed by Nigel | C2 was killed by a test that would usually miss even a complete fade | `kill_power_check.py` and `outputs/kill_power_check.json` added; C2's label changed. No published number or test changed. **The smallest effect that matters (17.1 points, the whole edge) was chosen after the result was known** | **C2 killed -> INCONCLUSIVE.** C1, C3 and C4 unchanged | **D4**, below |

## D4: the deviation (25 Dec 2026)

- **Pre-registered:** C2 is KILLED unless raw p is below 0.10 or the halves disagree in sign. That label is kept as the rule's output.
- **v2:** reports a second reading beside it, and the ledger verdict follows the reading.
- **Direction:** toward "not known". There is still no evidence of a fade that chance could not explain (p 0.618).
- **Reproduced before anything was changed**, from `data/`. All of the desk's figures match.

## Not affected

- The year-end score due on 2027-01-04 (C3) keeps its frozen base rates.
- `outputs/trials.csv` keeps the rule results.

## Challenges that did not change the result

- None logged.
