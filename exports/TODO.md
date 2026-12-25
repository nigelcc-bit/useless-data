# Exports: not exported, and why

Octopus Brain reads `exports/` under its
[export contract](https://github.com/nigelcc-bit/octopus-brain/blob/main/docs/EXPORT_CONTRACT.md).
Exported so far: `S4-T1`, `S4-T2`, `S4-T3` (Study 4, `studies/11-2026-fed-path-vs-term-premium/NOTE.md`, "What would change the view", triggers 1-3).

No `exports/indicators/` files: every series the exports use (`t10yie`, `dgs10`, `dgs2`, `acm_tp10`, `kw_tp10`) is already in `octopus-brain/config/indicators/`.

Tests available in `octopus/tests_registry.py` when this was written: `breakeven_rising_with_yield`, `all_at_or_above`, `level_at_or_above`, `rolling_r2_below`, `expanding_r2_below`.

## Study 4 (11-2026-fed-path-vs-term-premium)

- **Trigger 4 / P1 ("P1 is term-premium-led", NOTE.md line 171): not exported, by instruction.** It is a one-day live check on 9 Dec 2026 run by `src/live_p1.py`. Exporting it would also need a test for the D1 share (|dTP| / (|dTP| + |dRNY|) above 0.5 with the same sign as the yield change on one date) and an ACM risk-neutral yield indicator, neither of which exists.
- **Seed metadata differs.** The seeds in `octopus-brain/config/hypotheses/` use `frozen_commit: 596af1d`, `frozen_date: 2026-11-20`. 596af1d is the pre-registration commit and does not contain the triggers. The exports use the first commit of each claim's wording in NOTE.md (`git log --follow`): 42bb9e6 for T1 and T3, c117d73 for T2 (trigger 2 was changed from a percentile-level rule to the +50bp rule there). Both commits are dated 2026-11-19 (UTC). Once octopus-brain loads these exports, the seeds can be deleted there.

## Other studies

None of these has a NOTE, so there is no NOTE wording to copy. Each would also need a test or indicator that does not exist yet.

| Study | Statement | File | What is missing |
|---|---|---|---|
| 2026-11-testing-nasdaq-bear-trap | Open outcome: Nasdaq 100 close at or below 0.8 x H (24,979.58) within 120 days of the reclaim, open until 2027-05-04 | `RESULTS.md` line 157 | No NOTE. No Nasdaq 100 indicator in octopus-brain (licence of any source not checked). Needs a "level at or below" test; the registry has only `level_at_or_above`. |
| 2026-11-testing-nasdaq-bear-trap | Open outcome: a close at or above 31,224.47 (the 120-day high) by 2027-05-04 | `RESULTS.md` line 158 | No NOTE. No Nasdaq 100 indicator. `level_at_or_above` would fit once an indicator exists. |
| 2026-11-testing-nasdaq-bear-trap | "An S&P close below 7,267 would remove this argument" | `docs/Study1_Bear_Trap_Full_Report.md` line 497 | No NOTE, no review date. Needs a "level below" test; `spx` is vault-only, so the hypothesis would have to be vault. |
| 11-2026-retail-vs-funds-ai-selloff | Kill conditions: net retail selling of AI exposure (6 Oct to 5 Nov 2026), or leveraged long ETF shares shrinking in the next selloff leg; re-read mid-December 2026 | `PREREG.md`, "Scheduled re-read and kill conditions" | No NOTE. Retail flow and ETF shares-outstanding series are not indicators; the first condition is qualitative. |
| 11-2026-growth-value-derating | Would change if: Phase 1 ordering fails under the new style framework (re-read first week of Jan 2027), a COMPOSITION leg above 30%, or top-15 FCF-minus-SBC / NI back within 10pp of a year earlier | `RESULTS.md` section 9 | No NOTE. Quarterly filing aggregates, not monitored series; no matching test. |
| 2026-11-flush-or-regime | Pre-registered outcomes already settled (none triggered: v2 of 24 Dec 2026 reversed outcome 2; 3 is inconclusive). Candidate monitor: AI-supplier forward EPS revisions | `RESULTS.md` outcomes scorecard and "EXPLORATORY_UNTESTED" | No NOTE. Outcomes are resolved, not live. No EPS-revision indicator. |
| 11-2026-bandwidth-false-discovery | No monitoring triggers or kill criteria found | - | - |
