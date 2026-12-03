# T6 Variance Ratio

**Family:** return dynamics (prerequisite test) | **Pane:** separate | **Status:** new 3 Dec 2026; maths validated in Python, **not yet compiled in TradingView**

## Idea

Exhaustion signals (DeMark 9, RSI2, VIX Fix) assume a big drop tends to partly reverse. That is only true if short-horizon returns are **negatively autocorrelated**. The variance ratio tests this directly. Under a random walk, the variance of q-bar returns is q times the variance of 1-bar returns, so VR = 1. Mean reversion pushes VR below 1; trending pushes it above 1.

**Load this before trusting any exhaustion signal on a ticker.**

## Formula

Lo and MacKinlay (1988), on a rolling window of N bars, with $r_t = \ln(C_t / C_{t-1})$:

$$
\text{VR}(q) = \frac{\operatorname{Var}\!\left(r^{(q)}_t\right)}{q\,\operatorname{Var}(r_t)}, \qquad r^{(q)}_t = \sum_{i=0}^{q-1} r_{t-i}
$$

Homoskedastic test:

$$
z = \frac{\text{VR}(q) - 1}{\sqrt{\dfrac{2(2q-1)(q-1)}{3qN}}}
$$

Heteroskedasticity-robust test (the one to use, since volatility clusters):

$$
\hat\delta(j) = \frac{N \sum_t (r_t-\hat\mu)^2 (r_{t-j}-\hat\mu)^2}{\left[\sum_t (r_t-\hat\mu)^2\right]^2}, \qquad
\hat\theta(q) = \sum_{j=1}^{q-1} \left[\frac{2(q-j)}{q}\right]^2 \hat\delta(j), \qquad
z^* = \frac{\sqrt{N}\,(\text{VR}(q) - 1)}{\sqrt{\hat\theta(q)}}
$$

Also shows lag-1 autocorrelation $\hat\rho_1 = \operatorname{corr}(r_t, r_{t-1})$ over the window.

## How to read the numbers

| z* | Columns | Meaning for exhaustion signals |
|---|---|---|
| **<= -1.96** | Green | Mean-reverting over q bars. Exhaustion signals have a mechanism |
| -1.96 to 1.96 | Gray | Cannot reject a random walk. Expect forward returns after signals to equal drift |
| **>= +1.96** | Orange | Trending. Fading selloffs works against momentum |

| VR | Rough read |
|---|---|
| 0.8 | q-bar moves are about 20% less volatile than a random walk predicts: strong reversal |
| 1.0 | Random walk |
| 1.2 | q-bar moves extend: momentum |

**Small-sample bias:** VR sits slightly below 1 even on random walks (mean z of about -0.14 in the validation). Do not read z* of -0.5 as mean reversion.

## By asset class

| Asset | Use | Notes |
|---|---|---|
| **Single stocks** | Yes | As I recall, Lo-MacKinlay found individual stocks closer to slightly negative autocorrelation and portfolios positive; verify on your own sample |
| **Equity ETFs / indices** | Yes | Diversified indices tend to show less reversal than single names. Compare SOXX with its large holdings |
| **Bonds** | Yes, on price or yield | VR is direction-symmetric, so it works on yields too. Rates often trend across policy cycles |
| **Crypto** | Yes | Set q in calendar days (24/7). Expect regime switching between trend and chop |
| **FX** | Yes | Majors often sit close to a random walk at daily horizons |

**Settings:** q = 5 matches a 1-week reversal, the DeMark 4-bar comparison and the 5d z-score null. Try q = 2, 5, 10 but **count each as a test** (multiple testing).

## Failure modes

- The rolling z series is heavily autocorrelated: one regime shows up as weeks of green, not as many independent confirmations.
- The 252-bar window can straddle two regimes. Shorten N to see recent behaviour, at the cost of a noisier z.
- Validation: on 3000 fat-tailed random-walk windows, |z| > 1.96 occurred 4.6% (homoskedastic) and 4.8% (robust) of the time against a 5% target. See [`../validation/check_math.py`](../validation/check_math.py).

## Code

Copy the block below, or open [`T6_Variance_Ratio.pine`](T6_Variance_Ratio.pine) and use **Download raw file**. Paste into an empty Pine Editor.

<!-- CODE:START T6_Variance_Ratio.pine -->
```pinescript
//@version=5
// T6 Variance Ratio: is this ticker mean-reverting, random walk, or trending right now?
// Lo-MacKinlay (1988) VR(q) with homoskedastic and heteroskedasticity-robust z.
// Why it matters: exhaustion signals (DeMark 9, RSI2, VIX Fix) only have an edge if
// short-horizon returns are negatively autocorrelated (VR < 1). Under a random walk
// forward returns after a signal equal drift (toolkit section 3 Monte Carlo).
indicator("T6 Variance Ratio", max_bars_back=1000)

N = input.int(252, "Window (bars)", minval=60, maxval=800)
q = input.int(5, "Horizon q (bars)", minval=2, maxval=20)

r   = math.log(close / close[1])
rq  = math.log(close / close[q])
mu  = ta.sma(r, N)
v1  = ta.variance(r, N)
vq  = ta.variance(rq, N)
vr  = vq / (q * v1)
seH = math.sqrt(2.0 * (2 * q - 1) * (q - 1) / (3.0 * q * N))
zH  = (vr - 1) / seH
rho1 = ta.correlation(r, r[1], N)

// Heteroskedasticity-robust z* (Lo-MacKinlay theta-hat)
float zR = na
if bar_index > N + q + 1
    den = 0.0
    for i = 0 to N - 1
        den += math.pow(r[i] - mu, 2)
    theta = 0.0
    for j = 1 to q - 1
        num = 0.0
        for i = 0 to N - 1 - j
            num += math.pow(r[i] - mu, 2) * math.pow(r[i + j] - mu, 2)
        dj = N * num / (den * den)
        w  = 2.0 * (q - j) / q
        theta += w * w * dj
    zR := theta > 0 ? (vr - 1) * math.sqrt(N) / math.sqrt(theta) : na

col = zR <= -1.96 ? color.lime : zR >= 1.96 ? color.orange : color.gray
plot(zR, "Robust z*", style=plot.style_columns, color=col)
plot(zH, "Homoskedastic z", color=color.new(color.white, 40))
hline(0, color=color.gray)
hline(1.96, color=color.orange, linestyle=hline.style_dashed)
hline(-1.96, color=color.lime, linestyle=hline.style_dashed)

var table t = table.new(position.top_right, 2, 5, bgcolor=color.new(color.black, 20), border_width=1)
if barstate.islast
    verdict = zR <= -1.96 ? "Mean-reverting: exhaustion signals have a mechanism" : zR >= 1.96 ? "Trending: fading moves fights momentum" : "Random walk: signals ~ drift"
    table.cell(t, 0, 0, "VR(" + str.tostring(q) + ")", text_color=color.white)
    table.cell(t, 1, 0, str.tostring(vr, "#.###"), text_color=color.white)
    table.cell(t, 0, 1, "z homo / z* robust", text_color=color.white)
    table.cell(t, 1, 1, str.tostring(zH, "#.##") + " / " + str.tostring(zR, "#.##"), text_color=color.white)
    table.cell(t, 0, 2, "Lag-1 autocorr", text_color=color.white)
    table.cell(t, 1, 2, str.tostring(rho1, "#.###"), text_color=color.white)
    table.cell(t, 0, 3, "Window", text_color=color.white)
    table.cell(t, 1, 3, str.tostring(N) + " bars", text_color=color.white)
    table.cell(t, 0, 4, "Read", text_color=color.white)
    table.cell(t, 1, 4, verdict, text_color=color.yellow)
```
<!-- CODE:END -->
