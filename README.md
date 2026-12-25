# useless-data

> **Part of Nigel's research stack.** Map of every repo: [ATLAS.md](https://github.com/nigelcc-bit/octopus-brain/blob/main/ATLAS.md). AI agents: read [AGENTS.md](AGENTS.md) first.

Pre-registered market research: equities, rates, AI-selloff positioning and crypto-economics. Every piece of work is a false-discovery controller: write the hypothesis and the kill rule first, count every test, and report what failed as prominently as what survived. Governing rules: [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md). Every result is summarised in one machine-readable ledger, [`FINDINGS.md`](FINDINGS.md).

Nothing here is a trading recommendation.

## Where this fits

Public. Never put licensed, private or raw vendor data here. The full map is in [ATLAS.md](https://github.com/nigelcc-bit/octopus-brain/blob/main/ATLAS.md). This repo is the highlighted box.

```mermaid
flowchart LR
    subgraph M["Methods"]
        SK["llm-skills<br/>methods as skills"]
        EV["octopus-evolve<br/>gates for edits"]
    end
    subgraph R["Research repos (public, frozen claims)"]
        UD["useless-data<br/>studies and lookups"]
        FW["fed-watchers<br/>Fed and macro"]
        CL["cipher-lab<br/>cryptography labs"]
    end
    subgraph P["Private"]
        VA["octopus-vault<br/>private reports"]
        FD["octopus-fd-cache<br/>private raw data"]
        TR["octopus-trades<br/>advisory agents"]
    end
    subgraph B["Readers"]
        OB["octopus-brain<br/>daily monitor and site"]
        DB["weird-discord-bots<br/>Discord bots"]
        GB["Grok bots<br/>Iris and roster"]
    end
    SK --> UD & FW & CL
    UD & FW & CL -- "exports and FINDINGS.md, read only" --> OB
    UD & FW & CL -- "FINDINGS.md raw URLs" --> DB & GB
    OB -- "api JSON" --> DB & GB
    OB --> VA
    FD -- "derived results only" --> VA
    VA -- "archive lookups, read only" --> TR
    EV -. "gates edits" .-> DB & TR & GB
    classDef here fill:#1f6feb,color:#ffffff,stroke:#0b3d91,stroke-width:3px
    class UD here
    PCV502(["PCV-502<br/>overfitting checks"]) --> UD
    JKS501(["JKS-501<br/>Fed surprises"]) -.-> UD
    EDG503(["EDG-503<br/>SEC filings"]) -.-> UD
    MCK101(["MCK-101<br/>slide decks"]) -.-> UD
    WYC401(["WYC-401<br/>attack tests"]) -.-> UD
    classDef cat fill:#fff3cd,color:#000000,stroke:#d39e00,stroke-width:2px
    class PCV502,JKS501,EDG503,MCK101,WYC401 cat
```

Solid arrows are data flowing one way. Dotted arrows are checks. Grok bots are a separate bot team in the Grok app; their roster is drafted in `octopus-evolve/bots/` and they only read.

Yellow pills are outside open-source tools saved in an offline archive for this repo. A solid line is the main fit, a dotted line is an idea or support. None is wired in yet. What each codename is: [ATLAS toolbox](https://github.com/nigelcc-bit/octopus-brain/blob/main/ATLAS.md#toolbox).

### Who uses this repo

| Who | How |
|---|---|
| Claude Code | Builds studies and quick lookups on a branch, opens a PR. Never pushes to `main`. |
| Nigel | Reviews and merges with a merge commit. |
| Octopus Brain | Reads `exports/` and `FINDINGS.md` to re-test frozen claims daily. Read only. |
| Grok bots, Discord bots | Read `FINDINGS.md` through raw GitHub URLs. Read only. |
| octopus-vault | Receives the long reports built on these lookups. Reports are filed there, not here. |

### Start here

`FINDINGS.md`, then the study table below. Method rules: `RESEARCH_PROTOCOL.md`.

## What is in the repo

| Folder | What it holds |
|---|---|
| [`studies/`](studies/) | Full studies: pre-registration, code, tests, outputs, `RESULTS.md` |
| [`quick-lookups/`](quick-lookups/) | Fast single-question reads, lighter than a study ([index](quick-lookups/README.md)) |
| [`crypto-archives/`](crypto-archives/) | Crypto-economics studies and lookups, same rules ([readme](crypto-archives/README.md)) |
| [`tradingview-indicators/`](tradingview-indicators/) | Pine Script indicators (seller-exhaustion set TD and T1 to T9), each with a how-to-use page |
| [`core/`](core/) | Shared ingest, adjustment, features, statistics and reference YAML |
| [`exports/`](exports/) | Machine-readable triggers read by Octopus Brain under its export contract |
| [`scripts/`](scripts/) | `new_study.py`, `prereg.py` (hash-locked pre-registration), `check_findings.py` |
| [`FINDINGS.md`](FINDINGS.md) | One section per study or lookup, validated in CI by `check_findings.py` |

## Studies

| Study | Question | Status |
|---|---|---|
| [2026-11-testing-nasdaq-bear-trap](studies/2026-11-testing-nasdaq-bear-trap/) | Does reclaiming a broken 6-month low ("bear trap") predict better returns than buying any similar dip? | **Historical tests final, v3** (25 Dec 2026): no return edge found in 36 tests (smallest p 0.09). For the S&P 500 that rules out 2, 3 and 5 points at 20, 60 and 120 days (killed); for the Nasdaq it is **inconclusive**, 36 cases are too few. Also relabelled: reclaim rates 86% Nasdaq / 78% S&P are now prior-only, since simulated paths give 79% / 75%; retest rates 72% / 79% also prior-only (simulated 65% / 64%; only the S&P is above chance, and fragile). **Live 2026 case interim**: retest and a further 10% leg both happened; 20% drawdown vs regained high open until 4 May 2027 |
| [2026-11-flush-or-regime](studies/2026-11-flush-or-regime/) | After a violent AI-supply-chain decline, does the cross-section mean-revert (flush) or does leadership rotate (regime change)? | **Complete, v3** (25 Dec 2026): H1 inconclusive; H2 (see-saw) and H3 (crowding) now **inconclusive**, both were filed as killed by tests too weak to tell; H4 inconclusive (v1 said the driver rotated; the corrected test does not reject, p=0.17, low power); H5 prior only |
| [2026-11-exhaustion-model](studies/2026-11-exhaustion-model/) | After a fast drawdown, what separates exhaustion from escalation (Fed stance, VIX timing, credit, Korea exports vs a price-state baseline)? | **Complete** (underpowered by design; live checks 8 Feb and 24 Feb 2027): 0 of 69 tests survive BH; all layers killed or underpowered; H4 not run (data gap); [report](studies/2026-11-exhaustion-model/report/REPORT.md) |
| [11-2026-bandwidth-false-discovery](studies/11-2026-bandwidth-false-discovery/) | How much of a "pattern" found in stock data comes from the smoothing (KDE bandwidth) choice rather than real predictability? | **Complete**: spiky bandwidths manufacture fake edges on pure noise (supported); after costs every version lost 2005-2025 (killed); gross gap-down reversal weak; 2026 holdout inconclusive |
| [11-2026-fed-path-vs-term-premium](studies/11-2026-fed-path-vs-term-premium/) | How much of the 2026 rise in the 10-year yield is the expected Fed path versus the term premium? | **Complete, v2** (25 Dec 2026; live check 9 Dec 2026): H1, H4a and H5a now **inconclusive**, because the two models disagree (main model: almost all Fed path; second model: about an even split); H3, H4b killed; H2, H5b prior only; [note](studies/11-2026-fed-path-vs-term-premium/NOTE.md) |
| [11-2026-growth-value-derating](studies/11-2026-growth-value-derating/) | Why did the S&P 500 Growth forward P/E fall below Value's? | **Complete, v3** (25 Dec 2026; re-read after the 21 Dec 2026 style rebalance): rising forward EPS explains 95.5% of the de-rating; index reshuffle 5.7% (killed); inflated estimates (B) now **inconclusive**, at 50% confidence: the pre-registered rule passed (cash conversion fell 21.1 points), but it cannot separate inflated earnings from heavy AI investment. For the same reason a cash-backed catch-up (A) is now **inconclusive** too (was killed) |
| [11-2026-retail-vs-funds-ai-selloff](studies/11-2026-retail-vs-funds-ai-selloff/) | In AI-led Nasdaq selloffs, do funds lead and retail absorb, or does retail fear lead and funds amplify? | **Complete** (re-read mid-Dec 2026): H1 weak (retail adds 3x longs, cuts inverse); H2 inconclusive (same-week link only); H3 descriptive |
| [crypto: 11-2026-quantum-exposed-supply](crypto-archives/studies/11-2026-quantum-exposed-supply/) | How much BTC is quantum-exposed, how has it changed since 2009, and how much is irreducible? | **In progress** (data phase): structural exposure 1.935M BTC passes its benchmark check; operational and total exposure blocked: the full-history query is over the BigQuery cap and awaits the owner's decision |
| [2026-12-capex-who-gets-paid](studies/2026-12-capex-who-gets-paid/) | The day after Microsoft, Alphabet, Amazon or Meta raises its capex plan, do custom-chip stocks beat memory, compared with reports where plans did not change? | **Design stage**: pre-registration locked 22 Dec 2026, Revision 1 sets the mode to descriptive (the smallest effect it can detect is 4.5 points, over its 4.0 limit). No event-day return computed yet |

## Quick lookups

| Date | Lookup | Verdict |
|---|---|---|
| 2026-11-25 | [mu-regime-read](quick-lookups/2026-11-25-mu-regime-read/) | Weak (see RESULT.md) |
| 2026-11-26 | [thanksgiving-week-drawdown](quick-lookups/2026-11-26-thanksgiving-week-drawdown/) | Interim, v2: seasonal edge weak; whether it has faded now **inconclusive** (was killed); correction-year effect inconclusive; year-end scored 4 Jan 2027 |
| 2026-11-27 | [token-pricing](quick-lookups/2026-11-27-token-pricing/) | v2: **inconclusive** (pre-registered rule said killed, but one test leg was met largely by construction); forward test from 10 Jan 2027 |

### December 2026

| Date | Lookup | Verdict |
|---|---|---|
| 2026-12-14 | [oracle-funding-grade](quick-lookups/2026-12-14-oracle-funding-grade/) | Contradicted once (one event): the stock followed the earnings beat, not the weak funding numbers |
| 2026-12-15 | [bank-bear-signal](quick-lookups/2026-12-15-bank-bear-signal/) | Weak (55%): six-month returns not worse, but further 10% falls more common (38.9% vs 22.2%); one episode live since 10 Dec 2026 |
| 2026-12-18 | [nasdaq-death-cross](quick-lookups/2026-12-18-nasdaq-death-cross/) | v2: main test inconclusive (no gap found, but a 10-point gap would be caught only 29% of the time); live cross 15 Dec 2026, re-check 19 Jan 2027 |

## Scheduled re-checks

| Date | What |
|---|---|
| 9 Dec 2026 | Fed path vs term premium: live check. **Done**, recorded 14 Dec; no verdict changed |
| 18 Dec 2026 | Retail vs funds: re-read with JPM and Robinhood November data. **Overdue**: not done as of 25 Dec, and its two findings are past their `valid_until` date |
| 4 Jan 2027 | Thanksgiving lookup: score year-end |
| 8 Jan 2027 | Growth vs Value: re-read after the 21 Dec style rebalance |
| 10 Jan 2027 | Token pricing: forward test |
| 19 Jan 2027 | Nasdaq death cross: re-check the 15 Dec 2026 cross |
| 5 Feb / 4 May 2027 | Bear trap live case: 60-day and 120-day windows close |
| 8 Feb / 24 Feb 2027 | Exhaustion model: live checks |
| 15 Feb 2027 | Micron regime read: finding expires (spell length re-checked weekly until then) |

## How a study runs

```bash
python3 scripts/new_study.py <slug>                 # → studies/YYYY-MM-<slug>/
python3 scripts/new_study.py <slug> --area crypto   # → crypto-archives/studies/YYYY-MM-<slug>/
```

1. Fill in `PREREG.md` (question, hypotheses, verdict rules, number of tests), then hash-lock and commit it on its own, before computing anything:
   ```bash
   python3 scripts/prereg.py lock <study_dir>     # pip install -e ".[prereg]"
   ```
   Later changes go in a dated `## Revision` section, re-locked with `python3 scripts/prereg.py amend <study_dir>`.
2. Run the code, log every test, write `RESULTS.md` (verdicts, trial ledger, kill conditions, rivals).
3. Add the study's section to `FINDINGS.md` and run `python scripts/check_findings.py`.

Point `config/pins.yaml` at the `core/reference/*_v…` versions you freeze. Set `AI_STUDY_DIR` if more than one study is active.

## Install

```bash
python3 -m pip install -e ".[dev]"
PYTHONPATH=.:studies/2026-11-flush-or-regime pytest
```

## Findings ledger

[`FINDINGS.md`](FINDINGS.md) holds one `## studies/<folder>` or `## quick-lookups/<folder>` section per piece of work, a `Status: complete | interim | Run: YYYY-MM-DD | Source: <file>` line, and one YAML block with 3-8 findings. Killed and prior-only results are findings too. Re-running a study replaces its section; ids stay the same so links keep working.

Every finding has these fields (use `null` where not applicable). Read `hypothesis`, `verdict` and `finding` aloud together: they must make sense as a trio.

| Field | Meaning |
|---|---|
| `id` | `ud-<study-slug>-<short-key>`, unique and stable across re-runs |
| `study` | `studies/<folder>` or `quick-lookups/<folder>` |
| `type` | `quant` |
| `region` | `US` or `global` |
| `topic` | e.g. `equities`, `ai-supply-chain`, `rates`, `methods` |
| `hypothesis` | the statement that was tested, phrased positively |
| `verdict` | `supported`, `killed`, `weak`, `prior-only`, `inconclusive` or `interim`; always refers to the hypothesis |
| `finding` | one plain-English sentence for a non-expert, at most 30 words, results only, no advice |
| `key_stats` | 1-3 short, labelled, speakable stats; no jargon labels or markdown |
| `confidence` | the study's own stated confidence, else `null` |
| `numbers` | strings copied verbatim from `source_file`; every number in `finding` and `key_stats` must appear here |
| `source_file` | exact path of the file the numbers come from |
| `run_date` | `YYYY-MM-DD` |
| `valid_until` | `YYYY-MM-DD` if the result depends on live prices or a scheduled re-check, else `null` |
| `owner` | bot ID, never a name: `fx-NNN` (or `cx-NNN`) |
| `links_to` | ids of related findings, including `fw-...` ids in fed-watchers |
| `people` | `[]` |

`python scripts/check_findings.py` fails if a block does not parse, a field is missing or invalid, `owner` is not a bot ID, `finding` is over 30 words, `key_stats` has markdown or more than 3 entries, an id or section is duplicated, a number is not found verbatim in its source file, a spoken number is missing from `numbers`, or a folder under `studies/` with a `RESULTS.md` (or a README `## Answer` section) has no section. It warns when `valid_until` has passed.

A `killed` finding also needs a line in its source file: `Kill basis: <finding id> | smallest effect that matters <x> | 90% range <a> to <b> | chance of finding it <p>`, or `Kill basis: <finding id> | fact` for a plain factual check. Without one it fails if `run_date` is 2026-12-26 or later, and warns if older. See rule 7 in [`RESEARCH_PROTOCOL.md`](RESEARCH_PROTOCOL.md). CI runs it on every push.

## Related repos

- [fed-watchers](https://github.com/nigelcc-bit/fed-watchers): Fed and macro studies (findings ids `fw-...`)
- [octopus-brain](https://github.com/nigelcc-bit/octopus-brain): reads `exports/` to monitor the triggers these studies set
