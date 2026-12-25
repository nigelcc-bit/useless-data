# Study 4: Fed path vs term premium

**Question.** How much of the 2026 rise in the 10-year Treasury yield comes from the expected path of short rates versus the term premium, through what channel, and is the current mix unusual compared with past hiking cycles?

**Status.** Complete, **v2** (25 Dec 2026): H1, H4a and H5a relabelled from killed to **inconclusive**, because the two models disagree ([`REVISIONS.md`](REVISIONS.md)). P1 live check recorded 14 Dec 2026 (trigger 4 fired on the pre-registered D1 share; see below).

**Answer.** Under the primary model (ACM), the 2026 rise in the 10-year zero yield (+87bp, 31 Dec 2025 to 13 Nov 2026) is almost entirely the expected policy path (+89bp) rather than the term premium (-2bp). Kim-Wright splits it +48bp path / +42bp term premium. Both term-premium shares are below one half, so the pre-registered rule returns "path driven". But Kim-Wright misses half by only 3.1bp while the models differ by 44bp, so the reading is **inconclusive** (v2). In the model-free cross-check the par 10-year rose +97bp, all of it real yield (+98bp; breakeven -1bp). The 10-year has not decoupled from the 2-year (2026 R² 0.67, ranked 21st of 36 years; slope 0.73), and the term-premium level is high for the post-2008 era (96th percentile since 2015 under ACM, 99th under KW) but middling over 1990-2026 (43rd, 62nd); under ACM it was already that high on 31 Dec 2025 and did not drive the 2026 rise. None of the four tested hypotheses survives BH at q = 0.10. The two Kim-Wright-only positives carry little weight, because Kim-Wright's daily term premium is about half the yield change (R² 0.96-0.99; exploratory X1).

## Re-checks

| Check | Due | Status | Result |
|---|---|---|---|
| P1 live check: FOMC 9 Dec 2026 (`src/live_p1.py`) | When ACM publishes 9 Dec | **Done 14 Dec 2026** | ΔDGS10 -9bp (real -7, breakeven -2); ACM ΔRNY10 -0.3, ΔTP10 -2.0; D1 share **0.87** → **trigger 4 fired**. The TP change is only 0.22 of the par move, and KW was not yet published. One observation, no inference |
| Trigger 1: T10YIE >= 2.49% while DGS10 rises | By 31 Mar 2027 | Open | 2.11% on 9 Dec |
| Trigger 2: ACM TP10 >= 1.22% with KW >= 1.49% | By 31 Mar 2027 | Open | ACM 0.59% on 9 Dec; KW 0.90% on 4 Dec |
| Trigger 3: 2027 R² of ΔDGS10 on ΔDGS2 < 0.43 | From 1 Jan 2027 to 31 Mar 2027 | Not started | |

- Results: [`RESULTS.md`](RESULTS.md)
- Research note: [`NOTE.md`](NOTE.md) (`NOTE.docx` is the first issue, not updated)
- What changed between versions: [`REVISIONS.md`](REVISIONS.md)
- Pre-registration: [`PREREG.md`](PREREG.md) (frozen; deviations go in its dated section)
- Study rules: [`CLAUDE.md`](CLAUDE.md); programme rules: [`RESEARCH_PROTOCOL.md`](../../RESEARCH_PROTOCOL.md)
- Data and checksums: [`data/MANIFEST.md`](data/MANIFEST.md); fixtures: [`config/fixtures.yaml`](config/fixtures.yaml)

## Run

```bash
cd studies/11-2026-fed-path-vs-term-premium
python3 -m src.h1_attribution && python3 -m src.h2_hike_windows && python3 -m src.h3_decoupling \
  && python3 -m src.h4_oil && python3 -m src.h5_fomc && python3 -m src.fdr && python3 -m src.exhibits \
  && python3 -m src.x_exploratory   # exploratory X1-X2, not in the BH family
```

Re-running appends to `out/runs.csv` and marks earlier `out/tests_run.csv` rows as superseded.

## Run the data gates

```bash
cd studies/11-2026-fed-path-vs-term-premium
python3 -m pytest -q
```

Requires Python with pandas and PyYAML (plus numpy, scipy, statsmodels for the later analysis).

Nothing here is a trading recommendation.
