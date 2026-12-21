# AGENTS.md: useless-data

Pre-registered market research: equities, rates, AI-selloff positioning and crypto-economics. Every study states its hypothesis and kill rule before touching outcomes, counts every test, and reports killed results as prominently as survivors.

## Where this repo sits

Part of Nigel's research stack. **Map of every repo and how they connect: [ATLAS.md](https://github.com/nigelcc-bit/octopus-brain/blob/main/ATLAS.md).**

- **Reads from:** methods in [llm-skills](https://github.com/nigelcc-bit/llm-skills); models from [cipher-lab](https://github.com/nigelcc-bit/cipher-lab) (`cipherlab` package).
- **Read by:** [octopus-brain](https://github.com/nigelcc-bit/octopus-brain) (via `exports/` and `FINDINGS.md`) and Nigel's bots (read only).
- **Sibling:** Fed and macro studies live in [fed-watchers](https://github.com/nigelcc-bit/fed-watchers), not here.

## Start here

1. `FINDINGS.md`: one machine-readable section per study or lookup (ids `ud-...`).
2. `README.md`: study and lookup tables with verdicts.
3. `RESEARCH_PROTOCOL.md`: how every study is run.

## Layout

| Path | What |
|---|---|
| `studies/<folder>/` | Full studies: pre-registration (`PREREG.md`, hash-locked, or in `docs/` for older studies), code, tests, outputs, `RESULTS.md` |
| `quick-lookups/YYYY-MM-DD-<slug>/` | Single-question reads (`RESULT.md`), lighter than a study |
| `crypto-archives/` | Crypto-economics studies and lookups, same rules |
| `tradingview-indicators/` | Pine Script indicators, each with a how-to-use page |
| `core/` | Shared ingest, adjustment, features, statistics |
| `exports/` | Machine-readable triggers for Octopus Brain (see its `docs/EXPORT_CONTRACT.md`) |
| `scripts/` | `new_study.py`, `prereg.py`, `check_findings.py` (CI) |

**Folder names (final rule, all repos):** studies and reports are `YYYY-MM-<slug>`; quick lookups and dated notes are `YYYY-MM-DD-<slug>`. `scripts/new_study.py` creates the right name. Five older studies keep their original `MM-YYYY-<slug>` names (the `11` is the month, not a study number): `studies/11-2026-bandwidth-false-discovery`, `11-2026-fed-path-vs-term-premium`, `11-2026-growth-value-derating`, `11-2026-retail-vs-funds-ai-selloff` and `crypto-archives/studies/11-2026-quantum-exposed-supply`. They are not renamed because their paths are cited by `FINDINGS.md`, `exports/hypotheses/*.yaml` (read by Octopus Brain), a filed vault report and the bots, and frozen records cannot be edited. Do not create new `MM-YYYY-` folders.


## Rules for agents

- Work on a branch and open a PR. Never push to `main`. Merge with a merge commit, not squash.
- This repo is **public**: no secrets, API keys, licensed raw data (Financial Datasets, FactSet, Bloomberg) or private-repo contents.
- Never invent numbers. Every number in a finding is copied from its source file.
- Style: verdict first, numbers in bold, no em dashes, no emojis.
- New work: `scripts/new_study.py`, then `scripts/prereg.py` before any outcome. Run `python scripts/check_findings.py` and the tests before opening a PR.
- A challenge to a finished study (for example from Cora) either changes nothing (log it) or makes a new version: copy the old result to `versions/vN/`, keep the result file as the current version, and add a row to the study's `REVISIONS.md`. Never overwrite silently. Full rule: [`RESEARCH_REVISIONS.md`](RESEARCH_REVISIONS.md).
