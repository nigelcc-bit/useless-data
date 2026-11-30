# Results: In AI-led Nasdaq selloffs, do funds lead and retail absorb, or does retail fear lead and funds amplify?

Pre-registration: [`PREREG.md`](PREREG.md), dated 30 Nov 2026 and committed in **0304cf9** before any flow, sentiment or positioning statistic was computed. Data-mapping amendments: A1 (**ff191db**, CFTC splice) and A2 (**e38c69f**, pack file mapping); neither changed a hypothesis, threshold, lag or episode. Run 2026-11-30, seed 7, `python run_all.py`. Nothing here is a trading recommendation.

## Pre-registration table

Decision cells were filled 2026-11-30, after each test ran. The rule text is unchanged from the freeze.

| ID | Rule | Decision | Date |
|---|---|---|---|
| H1 | R1 up in >= 70% AND R2 down in >= 60% = HOLDS; R1 up in < 50% = KILLED; else WEAK | **WEAK**: R1 rose in **8 of 12** episodes (67%), R2 fell in **11 of 12** (92%) | 2026-11-30 |
| H2 | Peak at funds-first lag with NW \|t\| > 2 = HOLDS; peak at sentiment-first lag with \|t\| > 2 = KILLED; else INCONCLUSIVE (lag 0 counts as neither) | **INCONCLUSIVE**: peak at **lag 0** (same week), corr **-0.34**, NW t **-6.83** | 2026-11-30 |
| H3 | Descriptive, no p-values | Rebalancing flow median **6.0%** of QQQ dollar volume; **16.0%** on days NDX moves 3% or more | 2026-11-30 |
| BH | Benjamini-Hochberg q = 0.10 over H1 plus 13 H2 lags; HOLDS not robust to BH is scored WEAK | Did not change either verdict | 2026-11-30 |

## 1. Verdict box

```
VERDICT: H1 WEAK | H2 INCONCLUSIVE | H3 descriptive (mechanical flow is material) | confidence 45%
Claim: in Nasdaq selloffs since 2018, retail leans into 3x leveraged longs and out of inverse funds (B-like),
       but there is no evidence that funds move before sentiment or sentiment before funds (neither B nor A shown)
Method: 12 data-defined NDX drawdowns (>= 10% from the 120-day high, 2018 to Sep 2026); ProShares shares outstanding high-to-trough;
        CFTC leveraged-funds net (ES + NQ) vs AAII residual sentiment, weekly cross-correlation, lags -6..+6 (Newey-West);
        leveraged-ETF rebalancing identity AUM(t-1) x (L^2 - L) x r(t)
Data: ProShares official daily shares/AUM 2018-01-02 to 2026-11-27; CFTC TFF 2014-01-07 to 2026-11-17; AAII weekly 1987-07-24 to 2026-11-26;
      Yahoo NDX/QQQ/SMH/SOXX/S&P 500 | Trials counted: 19 (14 in the BH family)
```

**Decisive numbers**
- **Retail leaned in, but only through the 3x funds:** TQQQ shares rose in **11 of 12** selloffs and UPRO in **8 of 12**, while the 2x funds QLD and SSO gained shares in only **2 of 12** each (QLD fell in 9 and was unchanged in 1; SSO fell in 10). Equal-weighting the four funds gives R1 up in **8 of 12**, below the 70% bar, so H1 is **WEAK**. AUM-weighting, which is dominated by TQQQ, gives **11 of 12** (HOLDS, robustness only).
- **Inverse funds shrank in selloffs:** R2 fell in **11 of 12**. Holders sold downside bets into falling markets instead of adding to them, which is the opposite of the "retail fear leads" story in A.
- **No lead-lag:** the strongest link between hedge-fund futures positioning and AAII sentiment is **same-week** (corr **-0.34**, NW t **-6.83**, n = **445** weeks). By the pre-registered rule this is neither funds-first nor sentiment-first.

**One sentence:** in past Nasdaq selloffs retail added 3x leverage and cut inverse bets (consistent with B), but the weekly data cannot say whether funds or sentiment moved first.

Confidence is 45%. The H1 direction is robust in the 3x funds but not across all four long funds. H2's timing question is not answered at weekly frequency. The leveraged-ETF holder base is a proxy for retail (section 9).

## 2. Question and pre-registered hypotheses

When AI-led Nasdaq selloffs happen, who moves first?
- **A (Nigel's original theory):** retail fear leads; funds amplify, then cover into retail selling.
- **B:** funds de-risk first; retail buys the dip.
- **D:** mechanical flows (leveraged-ETF daily rebalancing, options) amplify moves regardless of anyone's view.

The confirmatory tests use 12 data-defined episodes from 2018-01-01 to 2026-09-30. **The Oct-Nov 2026 selloff had already been examined in chat before registration, so it is descriptive only** (section 7b).

- **H1 (supports B):** retail absorbs. Leveraged long ETF shares (R1) rise and leveraged inverse shares (R2) fall, NDX high to trough.
- **H2 (B over A):** hedge-fund futures positioning (F1) changes lead AAII sentiment (S1) changes.
- **H3 (D, descriptive):** size of the forced daily rebalancing flow of leveraged ETFs.

## 3. Method in brief

- **Episodes:** every NDX close at least 10% below its 120-session high, runs merged if fewer than 40 sessions apart; window = high date to trough date (`src/episodes.py`). 12 episodes, listed in PREREG before any flow was computed.
- **R1 / R2:** equal-weight mean % change in ProShares shares outstanding of TQQQ, QLD, UPRO, SSO (R1) and SQQQ, QID, SPXU, SDS (R2), on or before the high and trough dates.
- **F1:** CFTC TFF leveraged-funds net (long minus short) in E-mini S&P 500 plus E-mini Nasdaq-100 contracts. Changes are divided by the 156-week trailing sd of the net level.
- **S1:** AAII bull-bear spread minus its fitted value from an OLS on that survey week's NDX return. The fit uses 1987-07-22 to 2017-12-27 only (1,587 weeks, slope 0.75, R-squared 0.021); the coefficients are applied unchanged from 2018 on.
- **H2:** corr(dF1(w), dS1(w + k)) for k = -6..+6. CFTC Tuesday and AAII Wednesday are both mapped to the Friday of their week. The t-statistic is Newey-West (Bartlett, 6 lags).
- **H3:** flow(t) = sum of AUM(t-1) x (L^2 - L) x r(t) over the funds; every geared fund sells on a down day. The Nasdaq funds are shown as a share of QQQ dollar volume; SOXL + SOXS as a share of SMH + SOXX dollar volume, which is a proxy.

## 4. Data stamp

| Series | Source | Coverage | Notes |
|---|---|---|---|
| ProShares geared funds: shares, NAV, AUM | ProShares official file, via the pack | 2018-01-02 to 2026-11-27 | TQQQ equals the separately uploaded ProShares NAV file on all 2,239 overlapping days (test) |
| SOXL / SOXS shares | Rebuilt from etf.com flows, anchored on Direxion 27 Nov holdings (pack) | 2025-01-01 to 2026-11-27 | Pack reports max 0.45% error on a TQQQ test |
| CFTC TFF futures-only | publicreporting.cftc.gov, dataset gpe5-46if | 2014-01-07 to 2026-11-17 | Name change Feb 2022 spliced on a constant contract code; identical to the pack on all 510 overlapping rows (test) |
| AAII sentiment | aaii.com, via the pack | 1987-07-24 to 2026-11-26 | Last week appended by the pack from the results page |
| NDX, QQQ, SMH, SOXX, S&P 500 | Yahoo chart API | NDX from 1985-10-01; others 2017-06-01 to 2026-11-27 | `data/raw/MANIFEST.csv` |
| Quoted hedge-fund and retail figures | News write-ups of client notes (pack) | Sep to Nov 2026 | Timeline context only, never spliced |

## 5. Headline chart

![R1 and R2 per episode](outputs/episodes_r1_r2.png)

Other charts: `outputs/2026_timeline.png`, `outputs/2026_lev_shares.png`, `outputs/h2_crosscorr.png`, `outputs/h3_rebalance.png`, `outputs/aaii_vs_flows.png`.

## 6. Results table

### 6a. H1: per-episode retail proxies (high to trough, % change in shares outstanding)

| # | High | Trough | NDX | TQQQ | QLD | UPRO | SSO | **R1** | **R2** | F1 (sd) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2018-01-26 | 2018-02-08 | -10.2% | +6.1 | -2.2 | +7.3 | -1.4 | **+2.4** | **-12.8** | +1.8 |
| 2 | 2018-08-29 | 2018-12-24 | -23.0% | +67.0 | +3.1 | +18.9 | +6.2 | **+23.8** | **-23.1** | +2.6 |
| 3 | 2019-05-03 | 2019-06-03 | -11.1% | -1.6 | -4.4 | -7.7 | -6.5 | **-5.0** | **-5.0** | -0.4 |
| 4 | 2020-02-19 | 2020-03-20 | -28.0% | +63.4 | -5.6 | +49.6 | -4.0 | **+25.9** | **-21.2** | +2.2 |
| 5 | 2020-09-02 | 2020-09-23 | -12.8% | +26.6 | -0.6 | -6.2 | -14.1 | **+1.4** | **-10.0** | +2.2 |
| 6 | 2021-02-12 | 2021-03-08 | -10.9% | +22.5 | 0.0 | +5.9 | +0.3 | **+7.2** | **-11.6** | +0.9 |
| 7 | 2021-11-19 | 2022-12-28 | -35.6% | +171.0 | -5.2 | +32.2 | -18.5 | **+44.9** | **+51.1** | -2.0 |
| 8 | 2023-07-18 | 2023-10-26 | -10.9% | +7.4 | -12.0 | +12.1 | -22.3 | **-3.7** | **-6.6** | +1.2 |
| 9 | 2024-07-10 | 2024-08-07 | -13.6% | +8.6 | -7.2 | +1.0 | -10.8 | **-2.1** | **-17.6** | +0.7 |
| 10 | 2025-02-19 | 2025-04-08 | -22.9% | +44.2 | -5.3 | +29.0 | -9.1 | **+14.7** | **-14.0** | +1.3 |
| 11 | 2025-10-29 | 2026-03-30 | -12.1% | +12.3 | -7.3 | -4.9 | -17.9 | **-4.4** | **-12.1** | +0.6 |
| 12 | 2026-06-02 | 2026-07-29 | -11.3% | +9.4 | +3.5 | -0.8 | -4.1 | **+2.0** | **-17.8** | +2.7 |

Machine-readable, with the inverse funds by name: `outputs/h1_episodes.csv`.

| Statistic | Value |
|---|---|
| R1 > 0 | **8 of 12** (67%); rule needs 70% |
| R2 < 0 | **11 of 12** (92%); rule needs 60% |
| Rule verdict | **WEAK** |
| Beta(1,1) posterior, share of selloffs with R1 > 0 | mean **64%**, 90% interval **43% to 83%** |
| One-sided binomial p (R1 > 0 vs 50%) | 0.194; BH-adjusted 0.452 |
| Per fund, shares up in | TQQQ **11/12**, UPRO **8/12**, QLD 2/12, SSO 2/12; SQQQ 1/12, QID 2/12, SPXU 1/12, SDS 3/12 |
| F1, leveraged-funds net futures change (context) | rose in 10 of 12 episodes, median +1.26 sd: leveraged funds covered shorts or added longs in futures during selloffs |

**Reading.** The H1 direction is right in 8 of 12 episodes. The split by fund is the result: the 3x funds gained shares in nearly every selloff, and the 2x funds mostly lost them. Inverse funds shrank in 11 of 12, so retail took profits on downside bets as markets fell. The exception is the 2022 bear (episode 7), when inverse shares rose 51%.

### 6b. H2: cross-correlation of fund-positioning changes with sentiment changes

| Lag k (weeks) | -6 | -5 | -4 | -3 | -2 | -1 | **0** | +1 | +2 | +3 | +4 | +5 | +6 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Corr | -0.026 | +0.107 | -0.008 | -0.008 | +0.081 | +0.027 | **-0.337** | -0.036 | +0.121 | +0.034 | -0.031 | +0.117 | -0.005 |
| NW t | -0.58 | +2.20 | -0.16 | -0.16 | +1.67 | +0.59 | **-6.83** | -0.74 | +2.73 | +0.76 | -0.72 | +2.67 | -0.10 |
| BH p | 0.715 | 0.097 | 0.924 | 0.924 | 0.264 | 0.715 | **<0.001** | 0.715 | 0.036 | 0.715 | 0.715 | 0.036 | 0.924 |

k > 0 means funds move first; k < 0 means sentiment moves first. Weeks: 2018-01-05 to 2026-09-25, n = 439 to 445.

**Reading.** The dominant link is same-week and negative. In weeks when leveraged funds' net futures position rose (shorts covered), AAII sentiment fell relative to what that week's return implied. Under the pre-registered rule a lag-0 peak is **INCONCLUSIVE**.

Three off-peak lags clear |t| > 2 and survive BH:
- +2 and +5 (funds first), both positive;
- -5 (sentiment first), positive.

Their signs disagree with the lag-0 sign, they are small (about 0.11 to 0.12), and they point both ways, so I read them as noise or calendar structure, not as a lead. That reading is post-hoc; it is not a test.

### 6c. H3: mechanical rebalancing (descriptive)

| Statistic | Nasdaq funds (TQQQ, QLD, QID, SQQQ) | SOXL + SOXS (proxy) |
|---|---|---|
| Days | 2,238 (2018 on) | 477 (2025 on) |
| Median \|flow\| as % of daily dollar volume | **6.0%** of QQQ | **33.7%** of SMH + SOXX |
| 95th percentile | 18.7% | |
| Largest | 35.8% (2020-03-16) | 152.0% (2025-04-03) |
| Median on days with \|NDX\| >= 3% (122 days) | **16.0%** | |

The SOXL/SOXS proxy is large because SMH + SOXX trade far less than the underlying semiconductor stocks; read it as relative size, not as market share.

**-5% day scenario** (forced selling, $bn):

| Positions on | Nasdaq funds | as % of QQQ 20-day avg $ volume | S&P funds | SOXL + SOXS | as % of SMH + SOXX 20-day avg $ volume |
|---|---|---|---|---|---|
| 2026-10-06 | **-15.1** | -61.8% | -2.9 | **-8.7** | -123.1% |
| 2026-11-27 | **-11.0** | -26.3% | -2.4 | **-5.1** | -37.7% |

Share counts rose after 6 Oct, but the funds' prices fell further, so their AUM shrank: Nasdaq funds from $58.9bn to $42.9bn, and SOXL + SOXS from $27.2bn to $16.0bn. A -5% day now forces less selling than at the 6 Oct high, and against much higher volume.

## 7. Robustness

### 7a. Pre-registered variants

| Variant | Result | Status |
|---|---|---|
| R1/R2 AUM-weighted (weights on the high date) | R1 up **11 of 12**, R2 down 11 of 12 → **HOLDS** by rule (posterior mean 86%, 90% 68% to 97%) | Robustness only; weight is mostly TQQQ |
| SOXL/SOXS added (episodes 10-12, n = 3) | R1 up 2 of 3, R2 down 2 of 3 | **Prior only** (n < 8) |
| CFTC pull vs pack (2022 on) | Identical on all 510 overlapping rows | Data check |
| TQQQ upload vs pack | Identical shares and NAV on 2,239 days | Data check |

Micro futures and notional-weighted F1 were listed as robustness options in PREREG. They were not run, because H2's verdict hangs on the lag-0 peak, which no rescaling of F1 can move to another lag. Logged here as not run.

### 7b. Oct-Nov 2026 (DESCRIPTIVE only; seen in chat before registration)

| Item | Value |
|---|---|
| NDX high / low | 31,224.47 on 6 Oct; 25,028.98 on 20 Nov (**-19.8%**); 26,726.39 on 27 Nov |
| TQQQ shares | **483m → 610m** (6 Oct to 27 Nov) |
| SOXL shares (rebuilt) | **154m → 412m** |
| SQQQ shares | 66m → 30m |
| SOXS shares (rebuilt) | 63m → 18m, after first **rising to 169% of its 6 Oct level on 4 Nov** |
| Net bullish leveraged-ETF flow, three weeks to 9 Oct | **-6.0bn** (net bearish around the high) |
| Net bullish leveraged-ETF flow, weeks ending 9 Oct to 20 Nov | **+25.0bn** (7 weeks, 4 positive) |
| First quoted hedge-fund net selling | Goldman, AI equities, 8-14 Oct (reported 14 Oct) |
| CFTC leveraged funds, E-mini S&P net | -415,087 (6 Oct) → -234,978 (17 Nov); ES + NQ change **+2.56 sd** |
| AAII bull-bear spread, lowest Sep-Nov | -24.5 (week of 18 Sep) |

**Reading.**
- **The chat finding holds in part:** leveraged long shares rose through the selloff, and hedge funds were reported net selling from mid-October.
- **What it missed:** leveraged-ETF flow was **net bearish in the three weeks before and around the 6 Oct high**, and dip-buying began only in the week to 16 Oct, the same week as the first quoted hedge-fund selling.
- **SOXS:** inverse semis exposure rose until early November before collapsing.

So in 2026, retail and funds both de-risked into the top. Retail then bought the dip while funds kept selling stocks and covered futures shorts. Who moved first at the top is not settled by weekly data.

## 8. Trial ledger

All 19 trials are in `outputs/trials.csv`.

| Family | Trials | BH family | Notes |
|---|---|---|---|
| H1 | 3 (primary, AUM-weighted, SOX variant) | primary only | |
| H2 | 13 lags | all 13 | BH over 14 p-values (H1 + 13 lags) |
| H3 | 2 descriptive | no | no p-values |
| Descriptive 2026 | 1 | no | no test |

BH results:
- **H1 primary:** raw 0.194, adjusted **0.452**.
- **H2 lag 0:** adjusted **<0.001**.
- **Lags +2 and +5:** adjusted **0.036**.
- **Lag -5:** adjusted **0.097**.
- **All other lags:** adjusted >= 0.26.

## 9. Kill conditions and rival explanations

- **What would overturn B for 2026** (pre-registered re-read, mid-December 2026, when JPM's November Retail Radar and Robinhood's November metrics are out):
  - evidence of net retail selling of AI exposure between 6 Oct and 5 Nov, or
  - leveraged long ETF shares shrinking in the next selloff leg.
  - The pack's quoted figures already show single-stock retail weakening on the worst days (Vanda -$151m on 5 Nov; JPM November about $0.5bn a day). That is not net selling, but it is the direction to watch.
- **Rival 1: leveraged ETFs are not retail.** They are mostly but not only retail; some advisers and hedge funds trade TQQQ and SQQQ, which would blur H1.
- **Rival 2: share creation is mechanical.** When a 3x fund's price falls, holders who keep a fixed dollar exposure must buy shares, which raises the share count without any new view. R1 rising in 3x funds but falling in 2x funds fits that pattern as well as dip-buying. **This is the main reason confidence is 45%.**
- **Rival 3: CFTC leveraged funds are hedgers.** Their net futures position mixes hedges and basis trades. A rise during selloffs (10 of 12) fits short hedges being covered as cash books shrink, not a directional view.
- **Rival 4: the weekly grid is too coarse.** If the lead is a few days, it shows up only at lag 0, which is what H2 found.

### Post-results note (30 Nov 2026)

Written after the results; it changes no verdict.

- **R1 > 0 means net retail dollars came in.** ETF shares are created only when an authorised participant delivers cash or securities for them. A rise in shares outstanding therefore requires new money, and it is not a mechanical by-product of the price move.
  - This corrects the wording of Rival 2 above. A fixed-exposure holder topping up still has to put new dollars in; there is no share creation "without any new view" in the sense of no new money.
  - The open question is **motive**: constant-exposure top-ups (holders restoring a target dollar exposure after the fund's price fell) versus conviction dip-buying.
  - A dollar-flow decomposition (change in shares x NAV, split into the top-up needed to restore the pre-selloff dollar exposure and the remainder) can separate the two. It is a follow-up, not run here.
- **The 3x vs 2x split is the substantive H1 result.** TQQQ shares rose in **11 of 12** selloffs; the 2x funds QLD and SSO rose in only **2 of 12** each. The equal-weight R1 verdict (WEAK) averages two different behaviours.
- **H2's lag-0 correlation is negative** (corr -0.34): weeks when leveraged funds' net futures position rose (shorts covered) were weeks when AAII sentiment fell relative to returns. That is **consistent with funds covering into retail pessimism**. A weekly grid cannot order the two within the week, though, so it does not show who moved first.

## 10. Next step and repo path

- **Re-read:** mid-December 2026, as above (`valid_until` 2026-12-18 in FINDINGS).
- **Daily lead-lag:** a daily test with ProShares shares against daily futures positioning proxies would address Rival 4. CFTC is weekly, so it would need another fund-side series.
- **Rival 2:** a dollar-exposure decomposition of R1 (shares x NAV x leverage) would separate mechanical share creation from new money.
- **Daily lead-lag test:** daily leveraged-ETF flows (ProShares daily shares outstanding; etf.com daily flows in the pack) against daily hedge-fund proxies. CFTC is weekly only, so the fund side would come from a daily proxy, to be named and pre-registered before running.
- **Semis pair:** add ProShares USD (2x) and SSG (-2x) semis funds, which are in the pack (2018 on) but were not in this pre-registration. That gives a full-history semis version of R1/R2, instead of SOXL/SOXS from 2025 only.
- **Path:** `studies/11-2026-retail-vs-funds-ai-selloff/`. Rerun with `python run_all.py`; run tests with `python -m pytest -q tests`.

## Deviations from pre-registration

- **None in hypotheses, thresholds, lags or episodes.** Amendments A1 and A2 only map data.
- **H3 AUM on the NDX calendar** is forward-filled for at most 3 days where ProShares and Yahoo calendars differ. This is an implementation detail, not a change of measure.
- **H3 has no -1x funds:** PSQ and SH are not in the pack (A2), so -1x is absent.
- **F1 micro and notional variants** were listed as robustness options but not run; see 7a.
- **Descriptive extras in 7b** (pre-peak flow, SOXS path) were added after seeing the 2026 data. They are descriptive and carry no verdict.

## Known limitations (from PREREG)

- Leveraged-ETF holders are mostly but not only retail.
- CFTC "leveraged funds" include hedges and basis trades, so the study reads changes, not levels.
- Quoted prime-broker and JPM/Vanda figures use different methods and are 2026-only. They are timeline context and are never spliced into a series.
- There are few episodes (12), so the small-N rules apply.

## Final step

FINDINGS.md section `studies/11-2026-retail-vs-funds-ai-selloff` added; `python scripts/check_findings.py` and pytest pass.
