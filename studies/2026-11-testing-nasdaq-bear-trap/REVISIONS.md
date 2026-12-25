# Revisions: testing the Nasdaq bear trap

Follows the repo rule in [`RESEARCH_REVISIONS.md`](../../RESEARCH_REVISIONS.md).
- `RESULTS.md` is always the current version.
- Every file under `versions/` is frozen.

## Versions

| Version | Date | Who challenged | What was challenged | What changed | Verdict before -> after | Deviation from pre-registration |
|---|---|---|---|---|---|---|
| v1 | 2026-11-10, last updated 2026-12-01 | n/a (first issue) | n/a | First issue | n/a -> returns after a reclaim **killed**; reclaim rate **supported**; retest rate **supported**; live case **interim** | See `PREREG/README.md` |
| v2 | 2026-12-25 | Research desk check, relayed by Nigel | Both rates were listed as supported with no baseline, although Study A had tested them against simulated paths; Tier 1 A, B and C were still shown as pending | Tier 1 results for A, B and C entered from the files on disk; Study A's kill rule applied; two labels and FINDINGS changed. Nothing re-run | **Reclaim rate: supported -> prior-only. Retest rate: supported -> prior-only.** Returns after a reclaim (killed) and live case (interim) unchanged | **D-v2-1**, below |
| v3 | 2026-12-25 | Research desk check of every killed finding, relayed by Nigel | The kill on returns after a reclaim covered both indices, but the Nasdaq has only 36 cases | `src/kill_power_check.py` and `results/N01_power/kill_power_check.csv` added; one finding split by index. No published number or test changed. **The smallest edges that matter (2, 3 and 5 points at 20, 60 and 120 days) were chosen after the results were known** | **S&P 500: killed, unchanged, with the ruled-out edges now named. Nasdaq: killed -> INCONCLUSIVE** (new id `ud-testing-nasdaq-bear-trap-reclaim-nasdaq`) | **D-v3-1**, below |

## D-v2-1: the deviation (25 Dec 2026)

- **v1:** the 1 Dec update labelled both rates Supported and gave no baseline.
- **v2:** a rate that simulated paths with no support levels also produce is a base rate, not evidence about support. Both become prior only.
- **Not hidden:** the S&P retest rate passes its pre-registered test (p 0.004 against a bar of 0.0125) and Benjamini-Hochberg across Tier 1. It is not called supported, because the hypothesis covers both indices, the Nasdaq is at chance, and p runs up to 0.140 on the other models.

## D-v3-1: the deviation (25 Dec 2026)

- **Pre-registered (Study 1, H1):** killed if the placebo p is 0.05 or higher. That happens in both indices, and it stays on record.
- **v3:** a kill also needs the 90% range to rule out the smallest edge that matters. The S&P 500 meets that; the Nasdaq does not.
- **Reproduced before anything was changed**, from the Study 1 event lists with the study's own power code. All of the desk's figures match.

## Reproduction (v2)

Checked before anything was changed. The desk's scripts did not arrive with the request, so the check was written from its description. It used the study's engine on the Yahoo closes saved by the Thanksgiving and death-cross lookups, to 9 Nov 2026.
- **Breaks:** 43 (Nasdaq) and 86 (S&P), exact.
- **Rates:** 37 of 43, 67 of 86, 26 of 36 and 53 of 67, exact.

## Proposed dated addition: a longer-block null (not part of the study)

Study A's fake paths use 20-day blocks. The desk's private check found the S&P retest gap closes with one-year blocks (74.3%, p 0.37). A private repeat agrees: 73.9%, p 0.32 on 10,000 paths.

At the study's own 20-day setting the same repeat gives p 0.008 on 10,000 paths. In batches of 500, the number the study used, p runs from 0.004 to 0.020, so 6 of 20 batches would have missed the 0.0125 bar.

**These runs are unregistered and change nothing in v2.** To count, a block length and path number should first be written down as a dated addition to Study A.

## Open items, not handled in v2

- **Study D** has results on disk, including a pre-registered kill rule on the "analog" recovery rate, but has never been scored in `RESULTS.md`. It needs its own version.

## Challenges that did not change the result

- None logged.
