# 2026-12-capex-who-gets-paid

**Question.** On the trading day after Microsoft, Alphabet, Amazon or Meta raises its capex plan, does a custom-silicon basket (AVGO, MRVL) outperform memory (MU), compared with reporting days when plans did not change?

**Status.** Stage 1 (design). Mode `DESCRIPTIVE` since Revision 1 (detectable effect 4.5 points under the full rule, limit 4.0). No event-day return has been computed. Pre-registration: [`PREREG.md`](PREREG.md).

- Data gates: [`docs/capex_data_gates.md`](docs/capex_data_gates.md)
- Signal codebook: [`docs/capex_codebook.md`](docs/capex_codebook.md); ledger: [`data/capex_guidance_ledger.csv`](data/capex_guidance_ledger.csv); hand-check sheet: [`docs/capex_signal_spotcheck.md`](docs/capex_signal_spotcheck.md)
- Power and verdict reachability: [`docs/capex_power.json`](docs/capex_power.json), [`docs/capex_verdict_reachability.md`](docs/capex_verdict_reachability.md)

## Log

- **25 Dec 2026, a cited result changed.** `PREREG.md` section 1 cites `ud-flush-or-regime-h2-seesaw` for "supplier-buyer splits do not reliably reverse". That finding went from killed to **inconclusive**: 9 past cases, 90% range -5.5% to +12.6% over 63 days, and a 3% effect would be found 25% of the time. Read the citation as "not shown to reverse", not "shown not to reverse". `PREREG.md` is not edited, and no design choice, rule or threshold changes.

## Run

```bash
cd studies/2026-12-capex-who-gets-paid
python -m src.build_ledger && python -m src.gates    # ledger, releases, clashes, events (needs the raw pages)
python -m src.power && python -m src.power --reach   # G6 and reachability, about 3 minutes on 4 cores
python -m pytest
```

`python -m src.analysis --stage2` is the Stage 2 run. It refuses to start until `PREREG.md` is locked.

Source pages are not committed; `data/raw_manifest.csv` lists each file, its hash and its URL. All scripts and both coding passes were written by Claude Code.

Nothing here is a trading recommendation.
