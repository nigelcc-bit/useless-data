# Seller Exhaustion Toolkit: TradingView Pine Scripts + Research Notes

Handoff document for another AI or analyst. Built in a session on 23 Oct 2026 analysing SOXX and QQQ after a two-week semis selloff.

## 0. Context and purpose

- **User:** retail quant trader. Python, R, econometrics background. Wants testable signals, not chart lore.
- **Question being answered:** "Are sellers exhausted in semis (SOXX), and is this a good time to buy?"
- **Approach:** add five independent tests to TradingView one by one. Each test covers a different family of exhaustion evidence. Test 5 measures whether a signal has historically beaten the unconditional base rate.
- **Discipline expected:** compare every signal to the unconditional base rate, report sample sizes and confidence intervals, flag regime dependence, use a 1-bar execution lag in any backtest, and never trust curated chart examples.

## 1. Status of each script

| Script | Purpose | Status |
|---|---|---|
| TD Setup Free | DeMark 9 setup, perfection, TDST levels | Compiled and plotted on user's SOXX daily chart |
| T1 Volume Climax | Capitulation vs absorption volume | Loaded on chart (was hidden in last screenshot, output not reviewed) |
| T2 VIX Fix | Ticker-level panic (Williams VIX Fix) | Compiled and plotted |
| T3 VIX / VIX3M | Market-wide fear term structure | Compiled and plotted |
| T4 Breadth | % S&P above 20DMA, Nasdaq down-volume % | Compiled and plotted. Symbol mapping not independently verified |
| T5 Signal Base Rate | Forward return after signal vs all days | Compiled, table displayed |

All scripts are Pine Script v5. **Paste each into an empty Pine Editor.** The editor's default template is v6 with its own `indicator()` call, and pasting below it causes a compile failure (this happened once in the session).

## 2. Scripts

### 2.1 TD Setup Free (DeMark Setup 9 + Perfection + TDST)

Free substitute for the official "DeMARK 9-13" TradingView script (paid, USD 29.99/month as seen on 23 Oct 2026). Implements Setup only; **no 13 Countdown, no TD Combo**, so counts can differ slightly from Bloomberg's "TD Combo v1b".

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

**Reading:** green 9 = perfected buy setup, gray 9 = unperfected. Red step line = TDST from last buy setup (resistance; close above = down move likely over). Green step line = TDST from last sell setup (support).

**Known quirks:**
- TDST levels persist until the next 9 replaces them, so very old levels can linger far from price.
- TDST here uses the 9-bar high/low, a simplification. DeMark's definition varies by source (often bar 1's true high/low).
- An earlier, simpler version (no price flip, no perfection, no reset at 9, no TDST) existed in the session. It is superseded by this one.

**Rules summary (from memory of DeMark's published rules; verify against Bloomberg `DEMARK <GO>` or DeMark's own docs):**
- Price flip: buy setup begins when C[t-1] > C[t-5] and C[t] < C[t-4].
- Setup: 9 consecutive closes below the close 4 bars earlier.
- Perfection: low of bar 8 or 9 <= lows of bars 6 and 7.
- Countdown 13 (not implemented): after a 9, count non-consecutive bars with C <= L[t-2]; qualifier: low of bar 13 <= close of bar 8.
- TD Combo (not implemented): stricter countdown starting from setup bar 1.

### 2.2 T1 Volume Climax

```pinescript
//@version=5
indicator("T1 Volume Climax", overlay=true)
len = input.int(50, "Lookback")
z   = (volume - ta.sma(volume, len)) / ta.stdev(volume, len)
clv = (close - low) / math.max(high - low, syminfo.mintick)
rng = (high - low) / ta.atr(20)
capit  = z > 2.5 and close < close[1] and rng > 1.5
absorb = capit and clv > 0.5
plotshape(capit and not absorb, style=shape.xcross, location=location.belowbar, color=color.red, size=size.small)
plotshape(absorb, style=shape.triangleup, location=location.belowbar, color=color.lime, size=size.small)
```

**Reading:** red X = huge-volume wide-range down day closing near its low (sellers in control). Green triangle = same, but closing in upper half of range (selling absorbed, the exhaustion sign).

### 2.3 T2 Williams VIX Fix

```pinescript
//@version=5
indicator("T2 VIX Fix")
hc    = ta.highest(close, 22)
wvf   = (hc - low) / hc * 100
upper = ta.sma(wvf, 20) + 2 * ta.stdev(wvf, 20)
spike = wvf >= upper or wvf >= ta.highest(wvf, 50) * 0.85
plot(wvf, style=plot.style_columns, color=spike ? color.lime : color.gray)
plot(upper, color=color.orange)
plotshape(spike[1] and not spike, style=shape.circle, location=location.bottom, color=color.aqua, size=size.tiny)
```

**Reading:** green bars = panic spiking in this ticker. **Aqua dot (spike ending) is the actual signal.** Rising green bars mean panic is still building.

### 2.4 T3 VIX / VIX3M term structure

```pinescript
//@version=5
indicator("T3 VIX / VIX3M")
vix   = request.security("CBOE:VIX",   "D", close)
vix3m = request.security("CBOE:VIX3M", "D", close)
ratio = vix / vix3m
plot(ratio, linewidth=2)
hline(1.0, color=color.red)
hline(0.9, color=color.gray)
bgcolor(ratio > 1 ? color.new(color.red, 80) : na)
```

**Reading:** > 1.0 (red shading) = inverted term structure, market-wide panic. Cross back below 1.0 = panic easing. < ~0.9 = complacency. Sector selling with this ratio low indicates rotation, not capitulation.

### 2.5 T4 Breadth

```pinescript
//@version=5
indicator("T4 Breadth")
pct20 = request.security("INDEX:S5TW", "D", close)
uv    = request.security("USI:UVOLQ",  "D", close)
dv    = request.security("USI:DVOLQ",  "D", close)
downPct = dv / (uv + dv) * 100
plot(pct20, "% S&P > 20DMA", color=color.aqua, linewidth=2)
plot(downPct, "Nasdaq down-volume %", color=color.new(color.red, 50), style=plot.style_columns)
hline(15, color=color.gray)
hline(90, color=color.red)
plotshape(downPct >= 90, style=shape.xcross, location=location.top, color=color.red, size=size.tiny)
plotshape(downPct <= 10, style=shape.triangleup, location=location.bottom, color=color.lime, size=size.tiny)
```

**Reading:** blue line < ~15 = washed-out market. Red X = 90% down-volume day (capitulation). Green triangle = 90% up-volume day. A green triangle shortly after red Xs is the classic "buyers back" confirmation (Lowry-style 90% days).

**Unverified:** symbol names `INDEX:S5TW`, `USI:UVOLQ`, `USI:DVOLQ` were written from memory. They compiled on the user's chart, but confirm S5TW is "% of S&P 500 above 20DMA" by opening it on its own chart.

### 2.6 T5 Signal Base Rate

```pinescript
//@version=5
indicator("T5 Signal Base Rate", overlay=true)
h    = input.int(10, "Forward bars")
mode = input.string("VIX Fix", "Signal", options=["RSI2<5", "VIX Fix", "Volume climax"])

hc  = ta.highest(close, 22)
wvf = (hc - low) / hc * 100
wsp = wvf >= ta.sma(wvf, 20) + 2 * ta.stdev(wvf, 20)
z   = (volume - ta.sma(volume, 50)) / ta.stdev(volume, 50)
clv = (close - low) / math.max(high - low, syminfo.mintick)

sig = mode == "RSI2<5" ? ta.rsi(close, 2) < 5 : mode == "VIX Fix" ? (wsp[1] and not wsp) : (z > 2.5 and close < close[1] and clv > 0.5)
fr  = close / close[h] - 1

var sigR = array.new_float()
var allR = array.new_float()
if bar_index > h + 50
    array.push(allR, fr)
    if sig[h]
        array.push(sigR, fr)

f_hit(a) =>
    n = array.size(a)
    c = 0
    if n > 0
        for i = 0 to n - 1
            if array.get(a, i) > 0
                c += 1
    n > 0 ? c * 100.0 / n : na

plotshape(sig, style=shape.diamond, location=location.belowbar, color=color.yellow, size=size.tiny)

var table t = table.new(position.top_right, 3, 4, bgcolor=color.new(color.black, 20), border_width=1)
if barstate.islast
    table.cell(t, 0, 0, "", text_color=color.white)
    table.cell(t, 1, 0, "After signal", text_color=color.white)
    table.cell(t, 2, 0, "All days", text_color=color.white)
    table.cell(t, 0, 1, "N", text_color=color.white)
    table.cell(t, 1, 1, str.tostring(array.size(sigR)), text_color=color.white)
    table.cell(t, 2, 1, str.tostring(array.size(allR)), text_color=color.white)
    table.cell(t, 0, 2, "Mean " + str.tostring(h) + "d %", text_color=color.white)
    table.cell(t, 1, 2, str.tostring(array.avg(sigR) * 100, "#.##"), text_color=color.white)
    table.cell(t, 2, 2, str.tostring(array.avg(allR) * 100, "#.##"), text_color=color.white)
    table.cell(t, 0, 3, "Hit rate %", text_color=color.white)
    table.cell(t, 1, 3, str.tostring(f_hit(sigR), "#.#"), text_color=color.white)
    table.cell(t, 2, 3, str.tostring(f_hit(allR), "#.#"), text_color=color.white)
```

**Reading:** signal only has value if "After signal" clearly beats "All days" on both mean and hit rate. Switch signal via the gear icon; test forward bars 5, 10, 20.

**Limitations:**
- Signals cluster on consecutive days, so effective N is well below the displayed N.
- Strong trend periods inflate "All days" and penalise buy signals.
- Measures close-to-close from the signal bar (no 1-bar execution lag). Add a lag for a stricter test.
- No stops, no triple-barrier labelling, no regime split. It is a quick screen, not a backtest.

## 3. Python: why DeMark 9s are not rare

Monte Carlo used in the session. Gaussian random walk, sigma 1.2%/day, 400 simulated years.

```python
import numpy as np
rng = np.random.default_rng(0)

def setups(c):
    n = len(c); cnt = 0; ev = []
    for t in range(5, n):
        if c[t] < c[t-4]:
            if cnt == 0 and not (c[t-1] > c[t-5]):
                continue  # requires price flip to start
            cnt += 1
            if cnt == 9:
                ev.append(t); cnt = 0
        else:
            cnt = 0
    return ev

N = 252 * 400
for mu, sig, lab in [(0, 0.012, 'no drift'), (0.0005, 0.012, '+12.6%/yr drift')]:
    r = rng.normal(mu, sig, N); c = np.exp(np.cumsum(r))
    ev = setups(c)
    print(lab, 'buy 9s per year:', round(len(ev)/400, 2), 'naive 0.5^9 implies', round(252*0.5**9, 2))
    ev = np.array([e for e in ev if e + 10 < N])
    fwd = np.log(c[ev+5] / c[ev])
    print('  mean 5d fwd after 9:', round(fwd.mean()*1e4, 1), 'bp vs drift', round(mu*5*1e4, 1), 'bp')
```

**Output:** no drift: **3.59 buy 9s/year** (naive estimate 0.49), mean 5d forward +2.8bp vs 0bp. With drift: 2.89/year, +18.6bp vs +25bp drift.

**Conclusion:** a random walk prints 3 to 4 buy 9s a year because overlapping 4-bar differences are autocorrelated. Forward returns after a 9 equal drift. Any real DeMark edge must come from negative short-horizon autocorrelation (mean reversion) in the actual asset. Hypothesis to test: "a 9 adds nothing beyond its own 5-day return z-score."

## 4. Findings from the session (as of 23 Oct 2026, SOXX daily)

- **T5, VIX Fix signal, 10-day horizon:** after signal N = 244, mean +0.98%, hit 59.4%. All days N = 6296, mean +0.72%, hit 56.8%. Wilson 95% CI on 59.4% is about 53% to 65%, which contains the base rate. **Not significant.** Effective N is lower due to clustering.
- **Current read:** T2 VIX Fix still rising (panic building, no aqua dot). T3 ratio 0.891 (no market-wide fear). T4 73% of S&P above 20DMA, Nasdaq down-volume 56% (broad market healthy). TD buy 9 printed around 475 to 480, followed by a -6.8% day to 472.
- **Interpretation:** semis-specific rotation, not capitulation. Rotation bottoms tend to form slowly without a clean flush.
- **Historical SOXX observation (Sep 2024 to Oct 2026, one chart, n small):** about 10 sell 9s during the uptrend mostly failed; only 2 buy 9s, one marking the April 2025 low near 150.
- **Levels flagged:** TDST buy resistance 579.25; broken TDST sell support 554.81; reclaim zone about 520; invalidation about 465 to 470 (approximate, read from chart, not verified).
- **Exhaustion checklist:** T2 aqua dot + T1 green triangle + SOXX reclaim of ~520. Optional test 6: chart `SOXX/SPY` to see if relative weakness is stalling.

These readings are point-in-time and will be stale. Re-run on current data.

## 5. Suggested next steps

1. Add DeMark 13 Countdown and TD Combo to the TD script.
2. Move T5 logic to Python with proper validation: 1-bar lag, triple-barrier labels with sigma-scaled barriers, purged CV, Wilson CIs, regime split (above/below 200DMA, VIX/VIX3M).
3. Meta-labeling (Lopez de Prado, *Advances in Financial Machine Learning*, ch. 3): DeMark 9 or RSI(2) as primary side model; secondary classifier on vol regime, distance to TDST, breadth, gamma sign decides take/size.
4. HAR-RV (Corsi 2009) volatility forecast for sizing and barrier widths.
5. Test each exhaustion family for incremental information over the 5-day return z-score. Signals in this toolkit are correlated proxies for "large recent drawdown plus high vol"; stacking them is not independent confirmation.

## 6. Unverified items

- Practitioner thresholds (90% days, TRIN 2 to 3, % above 20DMA < 15, RSI(2) < 5, z > 2.5) are conventions from memory, not calibrated.
- DeMark rule details are from memory of published rules; proprietary Bloomberg variants may differ.
- T4 symbol names.
- The ~6% std dev of SOXX 10-day returns used in the significance estimate was assumed, not measured.
