# T2 Williams VIX Fix

**Family:** ticker-level panic | **Pane:** separate | **Status:** compiled on SOXX daily

## Idea

A synthetic "VIX" for any ticker: how far today's low sits below the highest close of the last 22 bars. When that drawdown spikes beyond its own recent distribution, holders of this ticker are panicking. **The signal is the spike ending (aqua dot), not the spike itself.** Rising green bars mean panic is still building.

## Formula

$$
\text{WVF}_t = 100 \times \frac{\max_{i \le 22} C_{t-i+1} - L_t}{\max_{i \le 22} C_{t-i+1}}
$$

$$
\text{Spike}_t = \{\text{WVF}_t \ge \mu_{20}(\text{WVF}) + 2\sigma_{20}(\text{WVF})\} \ \vee\ \{\text{WVF}_t \ge 0.85 \max_{50}(\text{WVF})\}
$$

$$
\text{Signal}_t = \text{Spike}_{t-1} \wedge \neg\,\text{Spike}_t
$$

## How to read the numbers

| Output | Meaning |
|---|---|
| WVF value | Current drawdown from the 22-bar high close, in %. A WVF of 12 means the low is 12% below the recent top close |
| Green columns | Panic spike in this ticker |
| Orange line | Mean + 2 sd band; columns above it are statistically unusual for this ticker |
| Aqua dot | First bar after a spike ends. The actual signal |

Levels scale with the asset's volatility, so compare WVF with its own band, not across tickers.

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **Stocks / ETFs** | Yes | High-vol names (semis) live at much higher WVF than SPY |
| **Bonds** | Use price (TLT, IEF, ZN1!) | A spike on TLT = bond price crash = yields spiking. On a yield chart (TVC:US10Y) the formula measures the wrong direction: you would need the mirror version (lowest close vs high) |
| **Equity indices** | Yes | Close cousin of the real VIX for SPX |
| **Crypto** | Yes | 22 bars is about 3 weeks on 24/7 daily bars, not a trading month |
| **FX** | Yes, direction-dependent | It measures falls in the quoted pair only. USDJPY panic for yen buyers shows up as a fall in USDJPY |

## Failure modes

- SOXX test (23 Oct 2026, 10-day hold, no lag): hit rate 59.4% vs 56.8% base, Wilson CI about 53% to 65%. **Not significant.** Re-test it in [T8](../t8-signal-base-rate-v2/) with lag and declustering.
- In a slow grind lower, WVF keeps re-spiking and dots appear mid-decline.

## Code

Copy the block below, or open [`T2_VIX_Fix.pine`](T2_VIX_Fix.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T2_VIX_Fix.pine -->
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
<!-- CODE:END -->
