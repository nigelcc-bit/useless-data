# TradingView indicators

Pine Script v5 indicators built in this research programme, each with a how-to-use page: the idea, the formula, what the numbers mean, notes by asset class, failure modes, and copy-paste code.

The theme so far is **seller exhaustion**: is a selloff ending, and do the classic exhaustion signals beat the base rate? Every indicator is a hypothesis to test, not a trading rule. Nothing here is a trading recommendation.

## Install (any indicator)

1. Open the indicator's folder below.
2. **Copy:** hover over the code block on its README and click the copy button. **Or download:** open the `.pine` file and use **Download raw file**.
3. In TradingView, open the Pine Editor, **delete the default template** (it is v6 with its own `indicator()` call; pasting below it fails to compile), paste, then **Add to chart**.

## Index

| # | Indicator | Question it answers | Family | Pane | Status |
|---|---|---|---|---|---|
| TD | [TD Setup Free](td-setup/) | Has the move run 9 bars against itself, and where is TDST? | Trend exhaustion | Price | Compiled |
| T1 | [Volume Climax](t1-volume-climax/) | Was today's huge-volume drop capitulation or absorbed? | Volume | Price | Compiled |
| T2 | [Williams VIX Fix](t2-vix-fix/) | Is panic in this ticker spiking, and has the spike ended? | Ticker panic | Separate | Compiled |
| T3 | [VIX / VIX3M](t3-vix-term-structure/) | Is there market-wide fear, or is this rotation? | Market fear | Separate | Compiled |
| T4 | [Breadth](t4-breadth/) | Is the whole market washed out, with 90% down days? | Internals | Separate | Compiled, symbols unverified |
| T5 | [Signal Base Rate](t5-signal-base-rate/) | Does a signal beat all days? (superseded by T8) | Evaluation | Price | Compiled |
| T6 | [Variance Ratio](t6-variance-ratio/) | Is this ticker mean-reverting, random walk or trending? | Return dynamics | Separate | New, not yet compiled |
| T7 | [HAR-RV](t7-har-rv/) | What vol should I size and set stops with? | Vol forecast | Separate | New, not yet compiled |
| T8 | [Signal Base Rate v2](t8-signal-base-rate-v2/) | Does a signal beat the same-regime base rate after lag, declustering and multiple testing? | Evaluation | Price | New, not yet compiled |
| T9 | [Online Logit](t9-online-logit/) | Do the exhaustion features together beat the base rate out of sample, and which matter? | ML (walk-forward) | Separate | New, not yet compiled |

## How to use bank

### Workflow for "are sellers exhausted, and is this a buy?"

1. **T6 first.** If robust z* is not negative, exhaustion signals have no mechanism on this ticker; treat everything below with suspicion.
2. **Context:** T3 (market fear) and T4 (breadth). Low fear plus healthy breadth means sector rotation, which tends to bottom slowly.
3. **Ticker panic:** T2 aqua dot (spike ended) and T1 green triangle (absorption). TD 9 near a TDST level.
4. **Evidence:** T8 on each signal **and** the "5d return z < -2" null, in the current regime. Log every combo tried and set the counter.
5. **All at once:** T9 Brier skill and weights.
6. **Size it:** T7's 1-sigma h-bar move. Units = risk budget / move; invalidation no tighter than about 1 sigma.

### Which indicators work on which assets

| Indicator | US stocks / ETFs | Bonds | Equity indices | Crypto | FX |
|---|---|---|---|---|---|
| TD Setup | Yes | Price (TLT, ZN1!); inverts on yields | Yes | Yes (24/7 bars) | Yes |
| T1 Volume Climax | **Best fit** | ETFs yes; futures roll noise | No volume | Single-exchange volume | No (tick volume) |
| T2 VIX Fix | Yes | Price only; inverts on yields | Yes | Yes | Falls in the pair only |
| T3 VIX / VIX3M | Context | MOVE would be the analogue | Context | Context | Context |
| T4 Breadth | Yes | No | Yes (US) | No | No |
| T6 Variance Ratio | Yes | Yes (price or yield) | Yes | Yes | Yes |
| T7 HAR-RV | Yes | Yes | Yes | Yes (set 365 bars/yr) | Yes (about 260) |
| T8 Base Rate v2 | Yes | Price only | Not the volume signal | Yes | Not the volume signal |
| T9 Online Logit | Yes | Price only | Volume feature drops out | Yes | Volume feature weak |

### Reading bonds correctly

Most of these indicators assume "price fell, is the selling done?". For bonds, apply them to a **price** instrument (TLT, IEF, or Treasury futures such as ZN1!). On a **yield** chart (such as TVC:US10Y) a fall in yield is a bond **rally**, so the buy and sell readings swap. T6 and T7 are the exceptions: they are direction-symmetric and work on yields directly.

### Numbers that mean the same thing on every asset

| Indicator | Threshold | Meaning |
|---|---|---|
| T6 z* | <= -1.96 / >= +1.96 | Mean-reverting / trending at 5% (single test) |
| T7 OOS R2 | > 0 | Forecast beats the naive 22-day average |
| T8 N | < 30 | Anecdote, not evidence |
| T8 Bonferroni p | < 0.05 | Survives the number of combos tried |
| T9 Brier skill | > 0 | Features beat the base rate out of sample |

Practitioner thresholds (z > 2.5 volume, RSI2 < 5, breadth < 15, 90% days, VIX/VIX3M 0.9) are conventions written from memory, not calibrated. T8 is where you test them.

## Folder layout

```
tradingview-indicators/
  README.md               this page
  build_readmes.py        embeds each .pine into its README (python build_readmes.py [--check])
  <indicator>/README.md   how-to-use page with formula and copy-paste code
  <indicator>/*.pine      source of truth; download raw from here
  notes/                  original research notes (23 Oct 2026 toolkit, 3 Dec 2026 v2)
  validation/             Python checks of the maths (VR size, RLS vs OLS, logit on noise, TD random-walk Monte Carlo)
```

Edit a `.pine` file, then run `python tradingview-indicators/build_readmes.py` so the README code block matches.

## Validation and open items

- [`validation/check_math.py`](validation/check_math.py): VR z size 4.6% / 4.8% at a 5% target on fat-tailed random walks; RLS equals OLS to 4 decimals; online logit Brier skill -0.018 on noise; normal CDF max error 7e-8.
- [`validation/td_random_walk_monte_carlo.py`](validation/td_random_walk_monte_carlo.py): about 3.6 buy 9s per year on a random walk, and forward returns after a 9 equal drift.
- T6 to T9 have **not been compiled in TradingView yet**. Expect small syntax fixes on first paste.
- T4 symbol names are unverified.

## Next (v3 ideas)

- Kalman local-linear-trend filter with an innovation z-score.
- 2-state HMM regime probability (proper fit in Python first; see the `regime-read` skill).
- SOXX/SPY relative strength with VR and a breakdown test.
- Triple-barrier labels in T8 and T9 instead of a fixed horizon.
