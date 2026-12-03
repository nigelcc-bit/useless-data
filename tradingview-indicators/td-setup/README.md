# TD Setup Free (DeMark Setup 9, Perfection, TDST)

**Family:** trend exhaustion (count-based) | **Pane:** on price | **Status:** compiled on SOXX daily (23 Oct 2026)

Free substitute for the paid "DeMARK 9-13" TradingView script. Setup only: **no 13 Countdown, no TD Combo**, so counts can differ from Bloomberg's TD Combo.

## Idea

Count consecutive closes below (buy setup) or above (sell setup) the close 4 bars earlier. Nine in a row marks a stretched move. "Perfection" requires the last bars to make new lows (or highs), so the move ended on pressure rather than drift. TDST is the high (or low) of the setup range, used as the level that says the move is over if reclaimed.

**Honest prior:** a Gaussian random walk prints about **3.6 buy 9s per year** (a naive 0.5^9 estimate says 0.49) and forward returns after a 9 equal drift. See [`../validation/td_random_walk_monte_carlo.py`](../validation/td_random_walk_monte_carlo.py). Any edge must come from mean reversion in the real asset, so check [T6](../t6-variance-ratio/) first.

## Formula

Buy setup count $n_t$:

$$
n_t = \begin{cases}
n_{t-1} + 1 & \text{if } C_t < C_{t-4} \text{ and } n_{t-1} > 0 \\
1 & \text{if } C_t < C_{t-4},\ n_{t-1} = 0 \text{ and } C_{t-1} > C_{t-5} \ \text{(price flip)} \\
0 & \text{otherwise}
\end{cases}
\qquad \text{signal when } n_t = 9 \text{ (then reset)}
$$

Perfection (buy), with bars numbered 1 to 9 inside the setup:

$$
\min(L_8, L_9) \le \min(L_6, L_7)
$$

TDST (buy) $= \max_{i \in \text{setup}} H_i$, a simplification (DeMark's own definition varies by source). Sell setups mirror all of this.

## How to read the numbers

| Output | Meaning |
|---|---|
| Green 9 below bar | Perfected buy setup |
| Gray 9 below bar | Unperfected buy setup (weaker) |
| Red step line | TDST from last buy setup. A close above it = down move likely over |
| Green step line | TDST from last sell setup. A close below it = up move likely over |

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **Stocks / ETFs** | Yes | In strong trends, sell 9s fail repeatedly (SOXX Sep 2024 to Oct 2026: about 10 sell 9s mostly failed, n small). Read 9s against trend direction with suspicion |
| **Bonds** | Use price (TLT, IEF, ZN1!), not yields | On a yield chart the meaning inverts: a buy 9 on yields = yields fell 9 days = a bond rally |
| **Equity indices** | Yes | Volume not needed |
| **Crypto** | Yes, but | 24/7 bars mean 9 calendar days, not 9 trading days. Strong trending regimes are common |
| **FX** | Yes | No volume needed |

## Failure modes

- TDST levels persist until the next 9, so stale levels can sit far from price.
- Counts depend on the bar close, so exchange session times change them (crypto daily close is UTC midnight on most feeds).
- Testing it: use [T8](../t8-signal-base-rate-v2/) with "TD buy 9" against the "5d return z < -2" null.

## Code

Copy the block below (GitHub shows a copy button on hover), or open [`TD_Setup_Free.pine`](TD_Setup_Free.pine) and use **Download raw file**. Paste into an **empty** Pine Editor: delete the default v6 template first.

<!-- CODE:START TD_Setup_Free.pine -->
```pinescript
//@version=5
indicator("TD Setup Free", overlay=true)

var int b = 0
var int s = 0
b := close < close[4] ? (b > 0 ? b + 1 : (close[1] > close[5] ? 1 : 0)) : 0
s := close > close[4] ? (s > 0 ? s + 1 : (close[1] < close[5] ? 1 : 0)) : 0

buy9  = b == 9
sell9 = s == 9
buyPerf  = buy9  and ((low <= low[2] and low <= low[3]) or (low[1] <= low[2] and low[1] <= low[3]))
sellPerf = sell9 and ((high >= high[2] and high >= high[3]) or (high[1] >= high[2] and high[1] >= high[3]))

hh9 = ta.highest(high, 9)
ll9 = ta.lowest(low, 9)
var float tdstB = na
var float tdstS = na
if buy9
    tdstB := hh9
    b := 0
if sell9
    tdstS := ll9
    s := 0

plotshape(buy9,  style=shape.labelup,   location=location.belowbar, color=buyPerf  ? color.green : color.gray, text="9", textcolor=color.white)
plotshape(sell9, style=shape.labeldown, location=location.abovebar, color=sellPerf ? color.red   : color.gray, text="9", textcolor=color.white)
plot(tdstB, "TDST buy",  color=color.red,   style=plot.style_stepline)
plot(tdstS, "TDST sell", color=color.green, style=plot.style_stepline)
```
<!-- CODE:END -->
