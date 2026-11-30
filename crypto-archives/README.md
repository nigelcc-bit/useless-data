# Crypto archives

Crypto-economics studies and quick lookups, kept apart from the equity programme but run under the same conventions: dated folders in `studies/` (scaffolded from `../studies/_template`) and `quick-lookups/` (see `../quick-lookups/README.md`), pre-registration committed before results, every test counted, killed results reported as prominently as survivors, and the governing rules in [`../RESEARCH_PROTOCOL.md`](../RESEARCH_PROTOCOL.md). Nothing here is a trading recommendation.

Pre-registrations are hash-locked with the same workflow as the equity studies: `python scripts/prereg.py lock|amend <study_dir>` (see `RESEARCH_PROTOCOL.md` rule 1).

## Studies

| Name | Question | Status |
|---|---|---|
| [11-2026-quantum-exposed-supply](studies/11-2026-quantum-exposed-supply/) | How much BTC is quantum-exposed, how has it changed since 2009, and how much is irreducible? | **Data gather** (pre-registered 29 Nov 2026) |

## Open housekeeping

- `scripts/check_findings.py` only recognises `## studies/<folder>` and `## quick-lookups/<folder>` headings and only scans the root `studies/` folder. It needs a `crypto-archives/...` heading pattern before a crypto study can enter `FINDINGS.md`. Not changed yet (noted 29 Nov 2026).
