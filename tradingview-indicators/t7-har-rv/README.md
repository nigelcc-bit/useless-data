# T7 HAR-RV Volatility Forecast

**Family:** volatility forecasting (sizing and barriers) | **Pane:** separate | **Status:** new 3 Dec 2026; maths validated in Python, **not yet compiled in TradingView**

## Idea

Volatility is persistent and has a long memory: today's vol depends on yesterday, last week and last month. The HAR model (Corsi 2009) regresses tomorrow's realized variance on those three averages. It is simple, hard to beat, and gives a forward-looking vol for **position sizing** and **stop/target widths** instead of a fixed ATR multiple.

This version is fitted **online by recursive least squares (RLS)**, so every forecast is made before the bar it predicts and the out-of-sample score in the table is honest.

## Formula

Daily realized variance from OHLC (no intraday data), overnight gap plus Garman-Klass:

$$
\text{RV}_t = \ln\!\left(\frac{O_t}{C_{t-1}}\right)^{2} + \tfrac{1}{2}\ln\!\left(\frac{H_t}{L_t}\right)^{2} - (2\ln 2 - 1)\ln\!\left(\frac{C_t}{O_t}\right)^{2}
$$

HAR in logs:

$$
\ln \text{RV}_{t+1} = \beta_0 + \beta_D \ln \text{RV}_t + \beta_W \ln \overline{\text{RV}}^{(5)}_t + \beta_M \ln \overline{\text{RV}}^{(22)}_t + \varepsilon_{t+1}
$$

RLS update with forgetting factor $\lambda$ (feature vector $x_t$, gain $k_t$):

$$
k_t = \frac{P_{t-1}x_t}{\lambda + x_t^\top P_{t-1} x_t}, \qquad
\hat\beta_t = \hat\beta_{t-1} + k_t\left(y_t - x_t^\top \hat\beta_{t-1}\right), \qquad
P_t = \frac{P_{t-1} - k_t x_t^\top P_{t-1}}{\lambda}
$$

Forecast variance with a lognormal correction, then annualised vol and the h-bar move:

$$
\widehat{\text{RV}}_{t+1} = \exp\!\left(\hat y_{t+1} + \tfrac{1}{2} s^2\right), \qquad
\sigma_{\text{ann}} = 100\sqrt{252\,\widehat{\text{RV}}_{t+1}}, \qquad
\text{move}_h \approx C_t \sqrt{h\,\widehat{\text{RV}}_{t+1}}
$$

## How to read the numbers

| Output | Meaning |
|---|---|
| Aqua line | Next-bar forecast vol, annualised % |
| White line | Realized 22-day vol |
| Gray dots | 1-year average of realized vol (the "normal" level for this ticker) |
| Aqua above white | Model expects vol to rise |
| **bD / bW / bM** | How much tomorrow's vol leans on yesterday, last week, last month. Typically all positive with bW + bM large |
| **Persistence** | bD + bW + bM. Near 1 = vol shocks die slowly |
| **1 sigma h-bar move** | Expected 1-sd move in price over h bars. Use it for stop widths and sizing: **units = risk budget / move** |
| **OOS R2 vs naive** | Out-of-sample gain over a 22-day average of log RV. **> 0** means the HAR earns its place on this ticker |

Rough annualised vol levels (from memory, approximate, check the gray dots instead): broad US equity ETFs mid-teens in calm markets, long Treasuries roughly similar or a little higher, semis about twice broad equities, major crypto several times broad equities.

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **Stocks / ETFs** | Yes | Earnings days produce gap spikes in RV; the model treats them as vol shocks |
| **Bonds** | Yes (TLT, IEF, ZN1!) | Rate vol jumps around FOMC and CPI days. On yield symbols (TVC:US10Y) the log-range formula still works, but the move is in yield units |
| **Equity indices** | Yes | SPX has gaps from the overnight session, captured by the gap term |
| **Crypto** | Yes | Set **Bars per year = 365**. No overnight gap, so the gap term is about 0 |
| **FX** | Yes | Set Bars per year about 260. Gap term only matters at the weekly open |

**Settings:** forgetting factor 0.995 gives an effective memory of about 1/(1-0.995) = 200 bars. Use 1.0 for no forgetting (expanding OLS).

## Failure modes

- The h-bar move uses square-root-of-time scaling and ignores vol mean reversion over the horizon. It overstates the move when vol is far above normal and understates it when vol is far below normal.
- Daily log RV is noisy, so OOS R2 against single-day RV is modest even for a good model. Judge it relative to 0.
- Validation: RLS with lambda = 1 matched batch OLS to 4 decimals. See [`../validation/check_math.py`](../validation/check_math.py).

## Code

Copy the block below, or open [`T7_HAR_RV.pine`](T7_HAR_RV.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T7_HAR_RV.pine -->
```pinescript
//@version=5
// T7 HAR-RV volatility forecast, fitted online by recursive least squares (RLS).
// log RV(t+1) = b0 + bD*log RV(t) + bW*log RV_5d(t) + bM*log RV_22d(t)   (Corsi 2009, log form)
// Daily RV proxy = overnight gap^2 + Garman-Klass intraday range variance (no intraday data needed).
// Every forecast is made before the bar it predicts, so the OOS R2 in the table is honest.
// Use: position sizing (risk / forecast vol), barrier widths, "is vol expanding or mean-reverting".
indicator("T7 HAR-RV Vol Forecast", max_bars_back=500)

lam  = input.float(0.995, "RLS forgetting factor (1 = no forgetting)", minval=0.95, maxval=1.0, step=0.001)
hH   = input.int(10, "Expected-move horizon (bars)", minval=1)
ann  = input.int(252, "Bars per year")
burn = input.int(250, "Training bars before scoring")

gap = math.log(open / close[1])
hl  = math.log(high / low)
co  = math.log(close / open)
gk  = 0.5 * hl * hl - (2 * math.log(2) - 1) * co * co
rv  = math.max(nz(gap * gap) + math.max(gk, 0), 1e-10)

lrvD  = math.log(rv)
lrvW  = math.log(ta.sma(rv, 5))
lrvM  = math.log(ta.sma(rv, 22))
lavgM = ta.sma(lrvD, 22)            // naive benchmark: 22-day mean of log RV
rv22  = math.sqrt(ta.sma(rv, 22) * ann) * 100

var theta = array.from(0.0, 0.0, 0.0, 0.0)
var P = array.new_float(16, 0.0)
var bool started = false
var float s2 = 0.5
var float sseM = 0.0
var float sseN = 0.0
var int nUpd = 0
var int nEval = 0

if bar_index > 30 and not started
    for i = 0 to 3
        array.set(P, i * 4 + i, 100.0)
    started := true

if started
    x = array.from(1.0, lrvD[1], lrvW[1], lrvM[1])
    yhat = 0.0
    for i = 0 to 3
        yhat += array.get(theta, i) * array.get(x, i)
    e = lrvD - yhat                       // out-of-sample error (theta not yet updated)
    if nUpd > burn
        sseM += e * e
        sseN += math.pow(lrvD - lavgM[1], 2)
        nEval += 1
    s2 := 0.98 * s2 + 0.02 * e * e
    Px = array.new_float(4, 0.0)
    for i = 0 to 3
        acc = 0.0
        for j = 0 to 3
            acc += array.get(P, i * 4 + j) * array.get(x, j)
        array.set(Px, i, acc)
    den = lam
    for i = 0 to 3
        den += array.get(x, i) * array.get(Px, i)
    for i = 0 to 3
        array.set(theta, i, array.get(theta, i) + array.get(Px, i) / den * e)
    for i = 0 to 3
        for j = 0 to 3
            array.set(P, i * 4 + j, (array.get(P, i * 4 + j) - array.get(Px, i) * array.get(Px, j) / den) / lam)
    nUpd += 1

// Forecast for next bar
fLog  = array.get(theta, 0) + array.get(theta, 1) * lrvD + array.get(theta, 2) * lrvW + array.get(theta, 3) * lrvM
varF  = math.exp(fLog + 0.5 * s2)       // lognormal mean correction
volF  = nUpd > burn ? math.sqrt(varF * ann) * 100 : na
moveH = math.sqrt(varF * hH)            // sqrt-time scaling, ignores vol mean reversion over h

plot(volF, "HAR forecast vol (ann %)", color=color.aqua, linewidth=2)
plot(rv22, "Realized 22d vol (ann %)", color=color.new(color.white, 40))
plot(ta.sma(rv22, 252), "1y avg realized", color=color.new(color.gray, 30), style=plot.style_circles)

var table t = table.new(position.top_right, 2, 7, bgcolor=color.new(color.black, 20), border_width=1)
if barstate.islast
    bD = array.get(theta, 1)
    bW = array.get(theta, 2)
    bM = array.get(theta, 3)
    r2 = nEval > 0 and sseN > 0 ? 1 - sseM / sseN : na
    table.cell(t, 0, 0, "bD / bW / bM", text_color=color.white)
    table.cell(t, 1, 0, str.tostring(bD, "#.##") + " / " + str.tostring(bW, "#.##") + " / " + str.tostring(bM, "#.##"), text_color=color.white)
    table.cell(t, 0, 1, "Persistence (sum)", text_color=color.white)
    table.cell(t, 1, 1, str.tostring(bD + bW + bM, "#.###"), text_color=color.white)
    table.cell(t, 0, 2, "Forecast vol (ann %)", text_color=color.white)
    table.cell(t, 1, 2, str.tostring(volF, "#.#"), text_color=color.aqua)
    table.cell(t, 0, 3, "Realized 22d (ann %)", text_color=color.white)
    table.cell(t, 1, 3, str.tostring(rv22, "#.#"), text_color=color.white)
    table.cell(t, 0, 4, "1 sigma " + str.tostring(hH) + "-bar move", text_color=color.white)
    table.cell(t, 1, 4, str.tostring(close * moveH, "#.##") + " (" + str.tostring(moveH * 100, "#.##") + "%)", text_color=color.yellow)
    table.cell(t, 0, 5, "OOS R2 vs naive", text_color=color.white)
    table.cell(t, 1, 5, str.tostring(r2, "#.###"), text_color=r2 > 0 ? color.lime : color.red)
    table.cell(t, 0, 6, "Scored bars", text_color=color.white)
    table.cell(t, 1, 6, str.tostring(nEval), text_color=color.white)
```
<!-- CODE:END -->
