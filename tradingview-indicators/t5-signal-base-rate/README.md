# T5 Signal Base Rate (superseded by T8)

**Family:** signal evaluation | **Pane:** on price (table) | **Status:** compiled. **Use [T8](../t8-signal-base-rate-v2/) instead**; kept for the record.

## Idea

A signal only matters if returns after it beat returns on **all** days. T5 compares the h-bar forward return after a signal with the unconditional base rate.

## Formula

$$
r^{(h)}_t = \frac{C_{t+h}}{C_t} - 1
$$

$$
\bar r_{\text{sig}} = \frac{1}{N_s}\sum_{t:\,S_t} r^{(h)}_t, \qquad
\bar r_{\text{all}} = \frac{1}{N}\sum_{t} r^{(h)}_t, \qquad
\text{hit} = \Pr\!\left(r^{(h)} > 0\right)
$$

## How to read the numbers

The signal has value only if the "After signal" column clearly beats "All days" on **both** mean and hit rate, with enough N. Example (SOXX, VIX Fix, h = 10, 23 Oct 2026): 0.98% vs 0.72% mean, 59.4% vs 56.8% hit, N = 244. Wilson CI about 53% to 65% contains the base rate, so **not significant**.

## Why T8 replaces it

| T5 limitation | T8 fix |
|---|---|
| Signals cluster, so N is inflated | Declustering: forward windows cannot overlap |
| No execution lag | Enters at the close of the bar after the signal |
| Trend periods inflate "All days" | Base rate is computed inside the same regime |
| No significance test | Wilson CI, binomial z, t-stat, Bonferroni-adjusted p |

## Code

Copy the block below, or open [`T5_Signal_Base_Rate.pine`](T5_Signal_Base_Rate.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T5_Signal_Base_Rate.pine -->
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
<!-- CODE:END -->
