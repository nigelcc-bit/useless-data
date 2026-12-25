# Revisions: token pricing

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULT.md` is always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-11-27 | n/a (first issue) | n/a | First issue, with a reviewer note the same day | n/a -> crack claim **killed** at 45%; revenue per compute dollar **killed** | See `RESULT.md`, "Deviations from pre-registration" |
| v2 | 2026-12-25 | Research desk check of every killed finding, relayed by Nigel | The ledger said killed although the reviewer note found one kill leg met largely by construction, and the revenue-per-compute finding rests on 7 quarters | A reading section added; two ledger labels changed. No number, rule or test changed. **No smallest effect was set: both labels are judged from the file, after the results were known** | Rule: KILLED -> KILLED (unchanged). **Crack reading and ledger verdict: killed -> INCONCLUSIVE. Revenue per compute dollar: killed -> PRIOR ONLY** | **D-v2-1**, below |
| v3 | 2026-12-25 | Research desk | `t_fit` left out the factor (nu + 3) / (nu + 1) in its covariance, so the two fat-tail p-values were too small | Two p-values changed: 0.055 becomes 0.056 and 0.090 becomes 0.163. No rule or test count changed. Claude, which Anthropic makes, found and checked this, and the study is partly about Anthropic. | Unchanged: crack **INCONCLUSIVE**, revenue per compute **PRIOR ONLY**, share versus price **PRIOR ONLY** | None. No deviation from the pre-registration's hypothesis or kill rule |

## D-v2-1: the deviation (25 Dec 2026)

- **Pre-registered:** KILLED if all three legs are met. They were, and that verdict is kept. `FORWARD_PREREG.md` says "The original verdict is not edited", and it is not: v2 adds a reading beside it.
- **Why the ledger moves:** a leg met largely by construction is weak evidence for a kill.
- **Conflict of interest.** Claude, which Anthropic makes, ran the study and wrote v2. The v1 label was the one favourable to Anthropic; v2 withdraws it without claiming the opposite.
- **Untouched:** `PREREG.md`, `FORWARD_PREREG.md`, `score_forward.py`, `outputs/forward_scores.csv` and `outputs/forward_trials.csv`.

## Challenges that did not change the result

- None logged.
