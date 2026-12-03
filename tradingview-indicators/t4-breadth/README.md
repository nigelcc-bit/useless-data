# T4 Breadth

**Family:** market internals | **Pane:** separate | **Status:** compiled; **symbol mapping not independently verified**

## Idea

A real washout hits most stocks, not just one sector. Two reads: the share of S&P 500 stocks above their 20-day average (how washed out), and the share of Nasdaq volume in declining stocks (how one-sided the selling is). Days with 90% down-volume are Lowry-style capitulation days. A 90% **up**-volume day shortly after is the classic "buyers are back" confirmation.

## Formula

$$
B_t = 100 \times \frac{\#\{i \in \text{S\&P 500}: C_{i,t} > \text{SMA}_{20}(C_i)\}}{500}
\qquad \text{(read from INDEX:S5TW)}
$$

$$
D_t = 100 \times \frac{\text{DownVol}_t}{\text{UpVol}_t + \text{DownVol}_t}
\qquad \text{(USI:DVOLQ, USI:UVOLQ)}
$$

$$
\text{90\% down day: } D_t \ge 90, \qquad \text{90\% up day: } D_t \le 10
$$

## How to read the numbers

| Output | Meaning |
|---|---|
| Blue line **< 15** | Washed-out market (convention) |
| Blue line **> 80** | Broad strength; a sector selloff here is rotation |
| Red X (D >= 90) | Capitulation-grade selling day |
| Green triangle (D <= 10) | 90% up-volume day. Most meaningful within days of red Xs |

On 23 Oct 2026: 73% above 20DMA, Nasdaq down-volume 56%. That is a healthy market, so the SOXX drop read as rotation.

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **US stocks / ETFs** | Yes | Built for this |
| **Bonds** | No | Equity breadth only |
| **Non-US equities** | No | Symbols are US-specific |
| **Crypto / FX** | No | No breadth analogue wired in |

## Failure modes

- **Verify the symbols.** `INDEX:S5TW`, `USI:UVOLQ`, `USI:DVOLQ` were written from memory. They compiled, but open S5TW on its own chart to confirm it is "% of S&P 500 above 20DMA".
- Breadth thresholds (15, 90%) are conventions, not calibrated.

## Code

Copy the block below, or open [`T4_Breadth.pine`](T4_Breadth.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T4_Breadth.pine -->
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
<!-- CODE:END -->
