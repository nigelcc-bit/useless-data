# T9 Online Logit Exhaustion Model

**Family:** machine learning (walk-forward) | **Pane:** separate | **Status:** new 3 Dec 2026; maths validated in Python, **not yet compiled in TradingView**

## Idea

Instead of eyeballing whether several exhaustion signs line up, fit a logistic regression that predicts "up over the next h bars after entry" from all of them at once. It learns bar by bar, and **only from labels that have already matured**, so every prediction is out of sample. Two outputs matter:

1. **Brier skill score**: do the features together beat always predicting the base rate?
2. **Weights**: which features carry the information? A TD-count weight near 0 tests "a 9 adds nothing beyond its own 5-day return z".

The features are correlated proxies for "large recent drawdown plus high vol". Stacking them is not independent confirmation, and the model shows that directly.

## Formula

Features at bar $t$, all scale-free and clipped to $[-4, 4]$:

| | Feature | Definition |
|---|---|---|
| $x_1$ | 5d return z | $\ln(C_t/C_{t-5}) \,/\, (\sigma_{60}\sqrt{5})$ |
| $x_2$ | VIX Fix z | $(\text{WVF}_t - \mu_{50}) / \sigma_{50}$ |
| $x_3$ | Volume z | $(V_t - \mu_{50}) / \sigma_{50}$ |
| $x_4$ | Close location | $4(\text{CLV}_t - 0.5)$ |
| $x_5$ | Distance to 200DMA | $\ln(C_t/\text{SMA}_{200}) \,/\, (\sigma_{60}\sqrt{200})$ |
| $x_6$ | RSI(2) | $(\text{RSI}_2 - 50)/25$ |
| $x_7$ | TD buy count | $n_t / 9$ |

Model and label (features at $t$, entry at close $t+1$, exit at close $t+1+h$):

$$
\hat p_t = \sigma\!\left(w^\top x_t\right) = \frac{1}{1 + e^{-w^\top x_t}}, \qquad
y_t = \mathbb{1}\{C_{t+1+h} > C_{t+1}\}
$$

Online SGD with L2 (bias not penalised), run when $y_t$ matures at bar $t+1+h$:

$$
w \leftarrow w + \eta\left[(y_t - \hat p_t)\,x_t - \lambda w\right]
$$

Scoring against the expanding base rate $\bar y$ (also known only from matured labels):

$$
\text{BS} = \frac{1}{n}\sum (\hat p_t - y_t)^2, \qquad
\text{BSS} = 1 - \frac{\text{BS}_{\text{model}}}{\text{BS}_{\text{base}}}
$$

## How to read the numbers

| Output | Meaning |
|---|---|
| Columns | Model P(up) minus base rate, in percentage points. Green = model more bullish than base |
| **Brier skill (OOS)** | **> 0**: features beat the base rate out of sample. **<= 0**: no incremental information. Expect values near 0; on pure noise the validation gave -0.018 |
| Scored / P(up) / base | Number of scored predictions, the current prediction, the base rate |
| Weights | Sign and rough size of each feature's effect. Negative weight on 5d return z = bigger drops predict better forward returns (mean reversion) |

A BSS of 0.01 to 0.02 on 1000+ scored bars that holds at h = 5, 10 and 20 is worth taking seriously. A single h with BSS 0.03 on 300 bars is not.

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **Stocks / ETFs** | Yes | All features active |
| **Bonds** | Use price (TLT, IEF, ZN1!) | On continuous futures, roll volume adds noise to the volume feature |
| **Equity indices** | Yes | No volume, so the volume feature is 0 and its weight stays near 0 |
| **Crypto** | Yes | Single-exchange volume. 200 bars = 200 calendar days for the trend feature |
| **FX** | Yes | Tick volume makes the volume feature weak |

## Failure modes

- Overlapping h-bar labels make consecutive updates correlated and the BSS noisy.
- Learning rate trades speed against stability. A higher rate tracks regime change but chases noise.
- Weights are only loosely comparable: features are roughly unit scale, not exactly standardised.
- Linear in features: it cannot learn "this only works below the 200DMA" except through $x_5$. For interactions, move to Python (meta-labeling, toolkit next step 3).

## Code

Copy the block below, or open [`T9_Online_Logit_Exhaustion.pine`](T9_Online_Logit_Exhaustion.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T9_Online_Logit_Exhaustion.pine -->
```pinescript
//@version=5
// T9 Online Logit Exhaustion Model: walk-forward logistic regression trained bar by bar.
// Target: P(close h bars after entry > entry), entry = close of the bar after the features.
// Features (scale-free, clipped to +-4): 5d return z, VIX Fix z, volume z, close location,
// distance to 200DMA, RSI(2), TD buy count. Weights update only when a label has matured,
// so every prediction is out of sample. The Brier Skill Score vs the expanding base rate
// answers the real question: do these exhaustion features beat "always predict the base rate"?
// BSS <= 0 means no incremental information. Weights show which features carry it
// (e.g. TD weight near 0 = DeMark adds nothing beyond the other features).
indicator("T9 Online Logit Exhaustion", max_bars_back=1000)

h    = input.int(10, "Label horizon (bars after entry)", minval=1)
lr   = input.float(0.02, "Learning rate", minval=0.001, step=0.005)
l2   = input.float(0.001, "L2 penalty", minval=0.0, step=0.0005)
burn = input.int(250, "Bars before scoring starts")

clip(x) => math.max(-4.0, math.min(4.0, nz(x)))
sigm(z) => 1.0 / (1.0 + math.exp(-z))

ret  = math.log(close / close[1])
sd60 = ta.stdev(ret, 60)
hc   = ta.highest(close, 22)
wvf  = (hc - low) / hc * 100
ma200 = ta.sma(close, 200)
wvfM = ta.sma(wvf, 50)
wvfS = ta.stdev(wvf, 50)
volM = ta.sma(volume, 50)
volS = ta.stdev(volume, 50)
rsi2 = ta.rsi(close, 2)

var int b = 0
b := close < close[4] ? (b > 0 ? b + 1 : (close[1] > close[5] ? 1 : 0)) : 0

f1 = clip(math.log(close / close[5]) / (sd60 * math.sqrt(5)))
f2 = clip((wvf - wvfM) / wvfS)
f3 = clip((volume - volM) / volS)
f4 = clip(((close - low) / math.max(high - low, syminfo.mintick) - 0.5) * 4)
f5 = clip(math.log(close / ma200) / (sd60 * math.sqrt(200)))
f6 = clip((rsi2 - 50) / 25)
f7 = b / 9.0
if b == 9
    b := 0

K = 8
var w = array.new_float(8, 0.0)
var float nY = 0.0
var float sY = 0.0
var float bsM = 0.0
var float bsB = 0.0
var int nScore = 0
var int t0 = na
float pNow = na

ready = bar_index > 260 + h
if ready and na(t0)
    t0 := bar_index

if ready
    y = close > close[h] ? 1.0 : 0.0
    pOld = pNow[h + 1]
    pBase = nY > 0 ? sY / nY : 0.5
    if bar_index - t0 > burn and not na(pOld)
        bsM += math.pow(pOld - y, 2)
        bsB += math.pow(pBase - y, 2)
        nScore += 1
    xo = array.from(1.0, f1[h + 1], f2[h + 1], f3[h + 1], f4[h + 1], f5[h + 1], f6[h + 1], f7[h + 1])
    zo = 0.0
    for i = 0 to K - 1
        zo += array.get(w, i) * array.get(xo, i)
    g = y - sigm(zo)
    for i = 0 to K - 1
        wi = array.get(w, i)
        reg = i == 0 ? 0.0 : l2 * wi
        array.set(w, i, wi + lr * (g * array.get(xo, i) - reg))
    nY += 1
    sY += y

xn = array.from(1.0, f1, f2, f3, f4, f5, f6, f7)
zn = 0.0
for i = 0 to K - 1
    zn += array.get(w, i) * array.get(xn, i)
pNow := ready ? sigm(zn) : na
baseNow = nY > 0 ? sY / nY : na
edgeNow = (pNow - baseNow) * 100

plot(edgeNow, "P(up) minus base rate (pp)", style=plot.style_columns, color=edgeNow > 0 ? color.lime : color.red)
hline(0, color=color.gray)

var table t = table.new(position.top_right, 2, 12, bgcolor=color.new(color.black, 20), border_width=1)
if barstate.islast
    bss = bsB > 0 ? 1 - bsM / bsB : na
    names = array.from("bias", "5d ret z", "VIX Fix z", "Volume z", "Close loc", "Dist 200DMA", "RSI2", "TD count")
    table.cell(t, 0, 0, "Brier skill (OOS)", text_color=color.white)
    table.cell(t, 1, 0, str.tostring(bss, "#.####"), text_color=bss > 0 ? color.lime : color.red)
    table.cell(t, 0, 1, "Scored / P(up) / base", text_color=color.white)
    table.cell(t, 1, 1, str.tostring(nScore) + " / " + str.tostring(pNow * 100, "#.#") + "% / " + str.tostring(baseNow * 100, "#.#") + "%", text_color=color.white)
    table.cell(t, 0, 2, "Weights", text_color=color.yellow)
    table.cell(t, 1, 2, "(features ~unit scale)", text_color=color.yellow)
    for i = 0 to K - 1
        table.cell(t, 0, 3 + i, array.get(names, i), text_color=color.white)
        table.cell(t, 1, 3 + i, str.tostring(array.get(w, i), "#.###"), text_color=color.white)
```
<!-- CODE:END -->
