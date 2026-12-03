# T1 Volume Climax

**Family:** volume / capitulation | **Pane:** on price | **Status:** loaded on SOXX daily, output not reviewed in the session

## Idea

Capitulation is a down day on huge volume and a wide range. The useful split is **where the bar closes**. A close near the low means sellers were still in control. A close in the upper half means the selling was absorbed by buyers, which is the exhaustion sign.

## Formula

$$
z^V_t = \frac{V_t - \overline{V}_{50}}{s_{V,50}}, \qquad
\text{CLV}_t = \frac{C_t - L_t}{\max(H_t - L_t,\ \text{tick})}, \qquad
R_t = \frac{H_t - L_t}{\text{ATR}_{20}}
$$

$$
\text{Capitulation}_t = \{z^V_t > 2.5\} \wedge \{C_t < C_{t-1}\} \wedge \{R_t > 1.5\}, \qquad
\text{Absorption}_t = \text{Capitulation}_t \wedge \{\text{CLV}_t > 0.5\}
$$

Thresholds (2.5, 1.5, 0.5) are conventions, not calibrated.

## How to read the numbers

| Output | Meaning |
|---|---|
| Red X | Capitulation with a weak close: sellers in control, not a bottom signal by itself |
| Green triangle | Absorption: huge selling met by buyers. The exhaustion candidate |
| Nothing for weeks | Normal. With z > 2.5 plus a wide-range down bar, expect only a handful per year |

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **Stocks / ETFs** | Best fit | Real consolidated volume. Watch index-rebalance and options-expiry days, which inflate volume without panic |
| **Bonds** | ETFs (TLT, IEF) yes; futures with care | Continuous futures (ZN1!) show volume jumps around contract rolls that are not selling pressure |
| **Equity indices** | No | SPX/NDX have no volume on TradingView. Use SPY/QQQ |
| **Crypto** | With care | Volume is single-exchange on most symbols; use a high-volume venue or an aggregated symbol |
| **FX** | No | Tick volume only; z-scores are not comparable to real volume |

## Failure modes

- One giant volume day lifts the 50-day mean and stdev, suppressing the next signals.
- Absorption on day 1 often gets retested. It is a candidate, not a confirmation; pair it with the [T2](../t2-vix-fix/) aqua dot.
- Tested as "Volume absorption" in [T8](../t8-signal-base-rate-v2/).

## Code

Copy the block below, or open [`T1_Volume_Climax.pine`](T1_Volume_Climax.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T1_Volume_Climax.pine -->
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
<!-- CODE:END -->
