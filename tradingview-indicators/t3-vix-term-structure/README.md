# T3 VIX / VIX3M Term Structure

**Family:** market-wide fear | **Pane:** separate | **Status:** compiled; read 0.891 on 23 Oct 2026

## Idea

Normally 30-day implied vol (VIX) sits below 3-month implied vol (VIX3M): the market pays more for longer insurance. When near-term fear overwhelms, VIX jumps above VIX3M and the curve **inverts**. Sector selling while this ratio stays low is **rotation, not capitulation**.

## Formula

$$
\rho_t = \frac{\text{VIX}_t}{\text{VIX3M}_t}
$$

$$
\rho_t > 1 \Rightarrow \text{inverted (panic)}, \qquad \rho_t < 0.9 \Rightarrow \text{complacent}
$$

The 0.9 line is a convention from memory, not a calibrated threshold.

## How to read the numbers

| Ratio | Meaning |
|---|---|
| **> 1.0** (red shading) | Market-wide panic. Historically clustered near equity lows, but it can stay inverted through a crash |
| **Crossing back below 1.0** | Panic easing. The more useful timing read |
| **0.9 to 1.0** | Elevated near-term concern |
| **< 0.9** | Calm or complacent. A sector selloff here is idiosyncratic |

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **US stocks / ETFs** | Yes, as context | Same value on every chart; it is a market regime, not a ticker signal |
| **Bonds** | Indirectly | Equity-vol based. For rates fear the analogue is the MOVE index (TradingView symbol not verified) |
| **Non-US equities** | Weak proxy | Local vol indices exist (VSTOXX, for example) but are not wired in here |
| **Crypto** | Context only | Crypto panics often happen with VIX calm |
| **FX** | Context only | Risk-off episodes move JPY and CHF, but the link is loose |

## Failure modes

- Daily close only; intraday inversions that recover by the close are invisible.
- Uses `request.security` on CBOE symbols; on charts in other time zones, bar alignment can shift by one day.

## Code

Copy the block below, or open [`T3_VIX_VIX3M.pine`](T3_VIX_VIX3M.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T3_VIX_VIX3M.pine -->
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
<!-- CODE:END -->
