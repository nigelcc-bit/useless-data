# T8 Signal Base Rate v2

**Family:** signal evaluation | **Pane:** on price (table + markers) | **Status:** new 3 Dec 2026, replaces [T5](../t5-signal-base-rate/); maths validated in Python, **not yet compiled in TradingView**

## Idea

The honest question for any signal: **after it fires, are returns better than on an ordinary day in the same regime, by more than luck allows, after counting every variant I tried?** T8 answers it on the chart, with an execution lag, non-overlapping trades, confidence intervals and a multiple-testing correction.

It includes **"5d return z < -2" as the null competitor**. An exhaustion signal is only interesting if it beats plain "it fell a lot".

## Formula

Signal on bar $t$, entry at close $t+1$, exit at close $t+1+h$:

$$
r_t = \frac{C_{t+1+h}}{C_{t+1}} - 1
$$

Declustering: a signal counts only if no counted signal fired in the previous h bars, so holding windows never overlap.

Wilson interval for the signal hit rate $\hat p$ with $n$ signals:

$$
\frac{\hat p + \frac{z^2}{2n}}{1 + \frac{z^2}{n}} \ \pm\ \frac{z}{1 + \frac{z^2}{n}}\sqrt{\frac{\hat p(1-\hat p)}{n} + \frac{z^2}{4n^2}}
$$

Hit rate versus base rate $p_0$ (same regime), and mean excess:

$$
z_{\text{hit}} = \frac{\hat p - p_0}{\sqrt{p_0(1-p_0)/n}}, \qquad
t = \frac{\bar r_{\text{sig}} - \bar r_{\text{base}}}{s_{\text{sig}} / \sqrt{n}}
$$

Bonferroni across $m$ combos tried: $p_{\text{adj}} = \min(1,\ m \cdot p)$. Normal CDF by Abramowitz-Stegun 26.2.17 (max error 7e-8 in validation).

## How to read the numbers

| Row | Meaning |
|---|---|
| **N** (red if < 30) | Declustered, roughly independent trades. Under 30 is anecdote |
| Mean h-bar % | Average return per trade vs an average day in the same regime |
| Hit rate % | Share of positive trades vs base |
| Wilson CI % | Plausible range for the true hit rate. Must sit **above** the base hit rate |
| z hit vs base | Above about 2 is suggestive for a single test |
| t mean excess / p | Is the return gap bigger than noise? |
| **Bonferroni p** | p times combos tried. **Set the counter honestly**: 5 signals x 3 holds x 3 regimes = 45, and at 45 the hurdle is about abs(z) 3.26 |
| **Verdict** | "Edge survives" only if Bonferroni p < 0.05, the Wilson lower bound beats the base rate, and the mean beats base |

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **Stocks / ETFs** | Yes | Run on the ticker and on its peers (pooling helps small N) |
| **Bonds** | Use price (TLT, IEF, ZN1!) | Signals assume "buy the dip"; on yield charts the direction inverts |
| **Equity indices** | Yes, except Volume absorption | No volume on SPX/NDX |
| **Crypto** | Yes | 24/7 bars, so h = 10 is 10 calendar days |
| **FX** | Yes, except Volume absorption | Tick volume only |

**Regime split:** the base rate is measured inside the same regime (above or below the 200-day average at the signal bar). A buy signal in a downtrend is compared with other downtrend days, not with a bull-market average.

## Failure modes

- Declustering throws away information. With few signals, pool across peers rather than turning it off.
- The Bonferroni counter only works if you are honest about everything you tried, including dropped versions.
- The chart history length sets the sample: on TradingView's free plan you may see fewer bars.

## Code

Copy the block below, or open [`T8_Signal_Base_Rate_v2.pine`](T8_Signal_Base_Rate_v2.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T8_Signal_Base_Rate_v2.pine -->
```pinescript
//@version=5
// T8 Signal Base Rate v2: replaces T5. Fixes its listed limitations:
//  - 1-bar execution lag (enter at close of the bar AFTER the signal)
//  - declustering: a signal counts only if no counted signal in the previous h bars,
//    so forward windows never overlap and N is closer to independent observations
//  - regime split, with the base rate computed inside the SAME regime
//  - Wilson CI, binomial z vs base rate, t-stat on mean excess, Bonferroni-adjusted p
//  - "5d return z < -2" included as the null competitor: an exhaustion signal is only
//    interesting if it beats plain "it fell a lot"
indicator("T8 Signal Base Rate v2", overlay=true, max_bars_back=1000)

h      = input.int(10, "Hold (bars after entry)", minval=1)
mode   = input.string("VIX Fix end", "Signal", options=["RSI2<5", "VIX Fix end", "Volume absorption", "TD buy 9", "5d return z < -2"])
regime = input.string("All", "Regime at signal bar", options=["All", "Above 200DMA", "Below 200DMA"])
declus = input.bool(true, "Decluster signals")
zc     = input.float(1.96, "z for Wilson CI")
nTests = input.int(1, "Combos tried so far (signal x hold x regime)", minval=1)

// Signals
rsi2 = ta.rsi(close, 2)
hc   = ta.highest(close, 22)
wvf  = (hc - low) / hc * 100
wsp  = wvf >= ta.sma(wvf, 20) + 2 * ta.stdev(wvf, 20)
vz   = (volume - ta.sma(volume, 50)) / ta.stdev(volume, 50)
clv  = (close - low) / math.max(high - low, syminfo.mintick)
rng  = (high - low) / ta.atr(20)
sd60 = ta.stdev(math.log(close / close[1]), 60)
z5   = math.log(close / close[5]) / (sd60 * math.sqrt(5))
ma200 = ta.sma(close, 200)

var int b = 0
b := close < close[4] ? (b > 0 ? b + 1 : (close[1] > close[5] ? 1 : 0)) : 0
td9 = b == 9
if td9
    b := 0

rawSig = switch mode
    "RSI2<5"            => rsi2 < 5
    "VIX Fix end"       => wsp[1] and not wsp
    "Volume absorption" => vz > 2.5 and close < close[1] and rng > 1.5 and clv > 0.5
    "TD buy 9"          => td9
    => z5 < -2

var int lastSig = -100000
sig = rawSig and (not declus or bar_index - lastSig > h)
if sig
    lastSig := bar_index

inReg = regime == "All" ? true : regime == "Above 200DMA" ? close > ma200 : close < ma200

// Forward return: signal at t-h-1, entry close t-h, exit close t
fr = close / close[h] - 1

var float nS = 0.0
var float sS = 0.0
var float qS = 0.0
var float hS = 0.0
var float nA = 0.0
var float sA = 0.0
var float hA = 0.0

if bar_index > 260 + h and inReg[h + 1]
    nA += 1
    sA += fr
    hA += fr > 0 ? 1 : 0
    if sig[h + 1]
        nS += 1
        sS += fr
        qS += fr * fr
        hS += fr > 0 ? 1 : 0

f_ncdf(x) =>
    ax = math.abs(x)
    tt = 1.0 / (1.0 + 0.2316419 * ax)
    d  = 0.3989422804 * math.exp(-ax * ax / 2)
    p  = d * tt * (0.319381530 + tt * (-0.356563782 + tt * (1.781477937 + tt * (-1.821255978 + tt * 1.330274429))))
    x >= 0 ? 1 - p : p

plotshape(sig and inReg, "Signal", style=shape.diamond, location=location.belowbar, color=color.yellow, size=size.tiny)

var table t = table.new(position.top_right, 3, 9, bgcolor=color.new(color.black, 20), border_width=1)
if barstate.islast
    pS = nS > 0 ? hS / nS : na
    pA = nA > 0 ? hA / nA : na
    mS = nS > 0 ? sS / nS : na
    mA = nA > 0 ? sA / nA : na
    sdS = nS > 1 ? math.sqrt(math.max(qS / nS - mS * mS, 0) * nS / (nS - 1)) : na
    k2 = zc * zc
    cen = nS > 0 ? (pS + k2 / (2 * nS)) / (1 + k2 / nS) : na
    hw  = nS > 0 ? zc * math.sqrt(pS * (1 - pS) / nS + k2 / (4 * nS * nS)) / (1 + k2 / nS) : na
    zHit = nS > 0 ? (pS - pA) / math.sqrt(pA * (1 - pA) / nS) : na
    tM  = nS > 1 and sdS > 0 ? (mS - mA) / (sdS / math.sqrt(nS)) : na
    pM  = na(tM) ? na : 2 * (1 - f_ncdf(math.abs(tM)))
    pAdj = na(pM) ? na : math.min(1.0, pM * nTests)
    edge = not na(pAdj) and pAdj < 0.05 and cen - hw > pA and mS > mA
    table.cell(t, 0, 0, mode + " | " + regime, text_color=color.yellow)
    table.cell(t, 1, 0, "Signal", text_color=color.white)
    table.cell(t, 2, 0, "Base (same regime)", text_color=color.white)
    table.cell(t, 0, 1, "N", text_color=color.white)
    table.cell(t, 1, 1, str.tostring(nS, "#"), text_color=nS < 30 ? color.red : color.white)
    table.cell(t, 2, 1, str.tostring(nA, "#"), text_color=color.white)
    table.cell(t, 0, 2, "Mean " + str.tostring(h) + "-bar %", text_color=color.white)
    table.cell(t, 1, 2, str.tostring(mS * 100, "#.##"), text_color=color.white)
    table.cell(t, 2, 2, str.tostring(mA * 100, "#.##"), text_color=color.white)
    table.cell(t, 0, 3, "Hit rate %", text_color=color.white)
    table.cell(t, 1, 3, str.tostring(pS * 100, "#.#"), text_color=color.white)
    table.cell(t, 2, 3, str.tostring(pA * 100, "#.#"), text_color=color.white)
    table.cell(t, 0, 4, "Wilson CI %", text_color=color.white)
    table.cell(t, 1, 4, str.tostring((cen - hw) * 100, "#.#") + " to " + str.tostring((cen + hw) * 100, "#.#"), text_color=color.white)
    table.cell(t, 0, 5, "z hit vs base", text_color=color.white)
    table.cell(t, 1, 5, str.tostring(zHit, "#.##"), text_color=color.white)
    table.cell(t, 0, 6, "t mean excess / p", text_color=color.white)
    table.cell(t, 1, 6, str.tostring(tM, "#.##") + " / " + str.tostring(pM, "#.###"), text_color=color.white)
    table.cell(t, 0, 7, "Bonferroni p (x" + str.tostring(nTests) + ")", text_color=color.white)
    table.cell(t, 1, 7, str.tostring(pAdj, "#.###"), text_color=color.white)
    table.cell(t, 0, 8, "Verdict", text_color=color.white)
    table.cell(t, 1, 8, edge ? "Edge survives" : "No evidence", text_color=edge ? color.lime : color.red)
```
<!-- CODE:END -->
