# Positioning, retail flow and sentiment pack (pulled 30 Nov 2026, AEDT)

| # | Item | Result | What you get |
|---|---|---|---|
| 1 | Hedge fund positioning (GS/MS prime), weekly since Sep 2026 | **Partly.** Prime-broker reports are client-only. Quoted figures plus a free official weekly proxy. | `hf_positioning_quoted_figures_sep_nov_2026.csv`: 19 dated figures with source URLs, Sep to Nov 2026. `cftc_tff_equity_index_futures_weekly_2022_now.csv`: CFTC leveraged-fund (hedge fund) positions in Nasdaq-100, S&P 500 and Russell futures, weekly 2022 to 17 Nov 2026. |
| 2 | Retail flow (JPM Retail Radar, Vanda), weekly since Sep 2026 (**key test**) | **Partly.** Not a clean weekly series. Quoted figures cover about half the weeks, plus free daily proxies with no gaps. | `retail_flow_quoted_figures_sep_nov_2026.csv`: 15 dated figures with URLs. JPM weekly totals for 3 complete weeks (Sep 24 to 30: $4.1bn; Oct 1 to 7: $5.7bn; Oct 8 to 14: $3.4bn), the August baseline ($6.9bn), Vanda daily/weekly NVDA flows, and the November daily average (~$0.5bn/day). `retail_proxy_weekly_2025_now.csv`: weekly leveraged ETF net bullish flow, ProShares bull/bear indicator, AAII spread. |
| 3 | Google Trends, 5y weekly, US | **Got it.** | 3 terms individually and together (same scale), 262 weeks. Also daily for the last 90 days. |
| 4 | Leveraged ETF shares outstanding history | **Got it.** | ProShares official daily shares outstanding / NAV / AUM 2018 to 27 Nov 2026 for TQQQ, SQQQ, QLD, QID, UPRO, SPXU, SSO, SDS, USD, SSG, ROM, REW (+ANTU/ANTY). SOXL, SOXS and NVDL shares rebuilt daily from flows (2025 to now). Daily $ flows for SOXL, SOXS, NVDL, NVDU, NVDX, TQQQ, SQQQ, TECL, SMH. |
| 5 | AAII sentiment | **Got it.** | Full weekly file 1987 to now from aaii.com. The latest week (reported 25 Nov) is appended from the results page because the .xls was one week behind. |

## Validation
- **ProShares vs etf.com flows**: daily TQQQ correlation **0.996**, SQQQ **0.998** (same-day dating). etf.com values a flow as change in shares × the **prior-day** price. Because of that, cumulative dollar flows run about 10 to 15% apart in a falling market; share counts are unaffected.
- **Share rebuild method** (etf.com flow ÷ prior close, counted backward from an issuer anchor): tested on TQQQ against ProShares' official shares, max error **0.45%** over 23 months.
- Anchors used:
  - SOXL: 412,200,060 shares, Direxion holdings file, 27 Nov.
  - SOXS: 17,918,272 shares, Direxion holdings file, 27 Nov.
  - **NVDL is approximate**: AUM $1.9bn ÷ NAV $13.55, from the GraniteShares page, 25 Nov.
- Share counts are on a split-adjusted (current share) basis. ProShares' file is already restated for splits; Yahoo closes are split-adjusted.

## Caveats
- **Hedge fund figures** come from news write-ups of client notes. Definitions differ:
  - Goldman "whole book" net leverage is in the 70s%; "US fundamental L/S" net is in the 40s%.
  - Morgan Stanley's figures are a different sample.
  - The 48.6% figure (15 Oct) is probably the fundamental L/S series; the write-ups don't specify.
- **CFTC leveraged funds** net futures is mostly hedges and basis trades, not directional stock books. Read the change, not the level.
  - Hedge funds cut S&P 500 futures shorts from -416k contracts (6 Oct) to -225k (17 Nov), a 3y z-score of +1.7. That fits with hedge funds cutting gross exposure.
  - The 24 Nov CFTC report wasn't out yet (Thanksgiving delay).
- **Retail**:
  - The JPM, Vanda and Kobeissi numbers each use their own method; don't splice them into one series.
  - The week to 21 Nov (-$250m tech ETFs, $2.5bn total retail ETF buying) is via Kobeissi, which doesn't name its underlying source.
  - Missing JPM weekly totals: Sep 2 to 23, Oct 15 to 28, and all of November. Only qualitative or partial numbers were found for those weeks.
- **Google Trends**:
  - Values are scaled 0 to 100 within each request. Use the combined file to compare terms; use the single-term files for shape.
  - "AI stocks crash" is very low volume, mostly 0. "Nvidia stock" peaked at 100 in the week of 8 to 14 Nov 2026.
  - The latest week is partial.
- **ProShares Bull/Bear indicator** is ProShares' own published gauge. Its definition is not stated in the file, so check before relying on it.

## What the data says (quick read, not a conclusion)
- **Retail leaned in through leveraged ETFs while hedge funds de-grossed**:
  - TQQQ shares rose from **483m (2 Oct) to 610m (27 Nov)**.
  - SOXL (rebuilt) rose from **157m (2 Oct) to 412m (27 Nov)**.
  - SQQQ fell from 66m to 30m and SOXS from 95m to 18m.
  - Net bullish leveraged ETF flow was **+$7.7bn** in the week to 16 Oct and **+$9.1bn** in the week to 6 Nov.
- **Single-stock retail cracked on the worst days.** Vanda: -$151m on 5 Nov. JPM: November retail buying averaged about $0.5bn/day against $2.3bn/day in January. **Nvidia was the exception.**
- **AAII bears are elevated but not extreme.** The bull-bear spread was -24.5 on 17 Sep and -20.7 on 12 Nov.

## Files
`1_hedge_fund_positioning/`, `2_retail_flow/`, `3_google_trends/`, `4_leveraged_etf_shares/`, `5_aaii/`. Raw ProShares Gearing Up workbook included.

## Sources
- Goldman/Morgan Stanley prime figures: Hedgeweek, Bloomberg via Investing.com, Reuters, Beinsure, ROIC.ai, Enterprise (URLs in CSV)
- JPM Retail Radar and Vanda figures: GMT Eight, Webull/Zhitong, TechFlow, Advisor Perspectives/Bloomberg, IBTimes, Hedgeweek, Crypto Briefing, Longbridge (URLs in CSV)
- CFTC Traders in Financial Futures: https://publicreporting.cftc.gov (dataset gpe5-46if)
- Google Trends: https://trends.google.com
- ProShares historical NAV/shares file and Gearing Up data: https://www.proshares.com/resources/data-downloads
- etf.com fund flows tool: https://www.etf.com/etfanalytics/etf-fund-flows-tool
- Direxion holdings files; GraniteShares NVDL page; Yahoo Finance daily closes
- AAII: https://www.aaii.com/sentimentsurvey/sent_results
