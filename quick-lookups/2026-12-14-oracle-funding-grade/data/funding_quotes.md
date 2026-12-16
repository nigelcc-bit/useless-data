# Reviewed by Nigel 16 Dec 2026: FUNDING WORSE kept as pre-registered (precedence rule); the 10-Q shows the $15.7bn facility undrawn, which favours the alternative HELD reading; neither reading changes P1 or P2.

Funding quotes for the outside-funding bar, Oracle FQ2 FY27 (call 14 Dec 2026, 5pm ET). Pulled about 00:10 UTC 15 Dec 2026 (run 1). Nigel may replace any quote here with his own; the classification in `outputs/bars_classified.csv` must then be re-run against the replacement.

Only verbatim text is scored (PREREG rule). Oracle had not posted prepared remarks at run time; the call quotes come from a third-party transcript (Investing.com) and should be checked against the webcast replay or Oracle's own transcript. That transcript contains at least one transcription error in the same CFO remarks ("95 billion to $95 billion of CapEx", where the release says $90 to $95 billion), so a word-level check is worth doing.

## Q1. Press release (primary source)

- **Speaker:** Oracle Corporation (press release, 14 Dec 2026)
- **Source:** https://investor.oracle.com/investor-news/news-details/2026/Oracle-announces-Strong-Q2-Results-beating-revenue-guidance-by-nearly-1-billion/default.aspx

> "These offerings completed the $20 billion capital markets raise outlined at Investor Day. With these issuances complete, Oracle confirms that it is fully funded for its fiscal 2027 through fiscal 2030 investment cycle, excluding refinancing of existing debt."

> "While it transitions back to positive free cash flow from Q2 FY 2027 through second half of FY 2028, Oracle expects to defer approximately $110 billion in upfront cash outlays through $40 billion in contracted customer prepayments, $45 billion in contracted customer provided hardware, and $25 billion in contracted vendor financing."

Release table footnote (4), a line that is non-zero for the first time in FQ2 FY27 (11m):

> "Represents amounts borrowed under a supplier credit agreement, net of repayments and principal payments under supplier financing arrangements for capital expenditures for certain cloud infrastructure assets."

## Q2. Call, prepared remarks

- **Speaker:** Hilary Maxson, CFO
- **Source:** Investing.com transcript, https://uk.investing.com/news/stock-market-news/earnings-call-transcript-oracle-tops-q2-2027-estimates-as-cloud-growth-accelerates-93CH-5036031 (the same passage appears in MarketBeat's transcript, https://www.marketbeat.com/earnings/reports/2026-12-14-oracle-co-stock/)

> "That completes the final capital raise we outlined at our Investor Day, meaning that we are now fully funded for our fiscal 2027 through fiscal 2030 investment cycle, excluding the refinancing of existing debt."

> "For greater transparency, we've updated our Investor Day funding bridge to show the approximate contribution of each of these mechanisms. [...] we'll defer approximately $110 billion in upfront cash outlays through around $40 billion in contracted customer prepayments, around $45 billion in contracted customer-provided hardware, and around $25 billion in contracted vendor financing."

> "We'll disclose one of our vendor financing arrangements in our 10-Q filing tomorrow. Without getting into too much detail, this is a $15.7 billion committed facility with a supplier, secured by the financed equipment, with a fixed interest rate of 5.5% and five-year amortization. Usage of any or all of this vendor financing is at our option."

> "We didn't enter into any lease contracts or other structured financing instruments to achieve the funding benefits shown in this bridge, nor do we need to do so in the future."

## Q3. Call, Q&A (Mark Moerdler, Bernstein)

- **Speaker:** Hilary Maxson, CFO
- **Source:** same transcript

> "Nothing new to look at here. The only thing that we did is after the Investor Day, we had a lot of requests, particularly from the debt market, I think, to clarify the approximate size of each of these buckets."

## Context: what the Investor Day said (28 Oct 2026)

- Release: "Vendor financing, customer-provided hardware and customer prepayments are expected to reduce upfront cash requirements through the transition to positive free cash flow." No amount per mechanism is given in the release text. https://investor.oracle.com/investor-news/news-details/2026/Oracle-Investor-Day-2026-Accelerating-Value-Creation/default.aspx
- CFO deck: a funding bridge showing "~50% Reduction in Upfront Cash Requirements" on "~$220B Total Capex". Bar values per mechanism are not in the extracted PDF text (they may be on the chart image; not checked). https://s23.q4cdn.com/440135859/files/doc_downloads/2026/10/Oracle-Investor-Day-Meeting/vFinal/2026-Investor-Day-CFO-presentation.pdf

## Reading used for run 1

- **HELD leg is met:** "fully funded ... excluding the refinancing of existing debt" and "nor do we need to do so in the future" explicitly reaffirm no external raise beyond the cap.
- **WORSE leg is met (rule 3):** the company quantifies a specific vendor-financing arrangement, a $15.7bn committed supplier facility (5.5% fixed, five-year amortisation, secured on equipment), plus $25bn of contracted vendor financing in total, presented as deferring capex cash outlays. Neither amount was stated in the Investor Day release text. The release also shows the first non-zero line for a supplier credit agreement.
- **Both ways, so WORSE takes precedence** (PREREG rule) -> **FUNDING WORSE**.
- **Alternative reading, for Nigel:** management says the bridge total (~$110bn, ~50%) is unchanged and only the split is new. If "new or larger" is read as requiring a bigger total than the Investor Day bridge, the WORSE leg fails and the bar is **FUNDING HELD**. If the Investor Day chart already showed ~$25bn of vendor financing, that strengthens the HELD reading. Either way, the funding score stays negative (see `outputs/bars_classified.csv`), so the sign tested in P1 does not depend on this call.

## Q4. 10-Q for FQ2 FY27 (added in run 2, 15 Dec 2026)

- **Speaker:** Oracle Corporation, Form 10-Q for the quarter ended 30 Nov 2026, filed 15 Dec 2026 (accepted 21:10 UTC, after the scored 15 Dec close), accession 0001193125-26-497485
- **Source:** https://www.sec.gov/Archives/edgar/data/1341439/000119312526497485/orcl-20261130.htm (read via the Firecrawl Alexandria SEC EDGAR provider; sec.gov is not reachable directly from this session)

Notes to the financial statements:

> "Supplier Credit Agreement During the second quarter of fiscal 2027, we entered into a secured delayed draw term loan credit agreement with a supplier that provides for aggregate commitments of up to $15.7 billion (the Supplier Credit Agreement). Borrowings may be drawn in separate tranches through March 29, 2029, subject to customary conditions. Each tranche matures five years after its funding date and is repayable in 20 equal quarterly installments of princip[al ...]"

> "These borrowings bear interest at a fixed annual rate of 5.50% and may only be used to fund specified equipment purchases for approved data center deployments and related transaction costs and aggregate borrowings may not exceed the purchase price of the equipment acquired or to be acquired with such borrowings. Obligations under the Supplier Credit Agreement are secured by first-priority liens on the financed equipment [...]"

MD&A:

> "As of November 30, 2026, no borrowings were outstanding under the Supplier Credit Agreement."

**Effect on the run 1 reading:** none applied. The 10-Q confirms the call's description of the facility (amount, rate, five-year amortisation, secured on equipment) and adds that it was entered into during FQ2 and was undrawn at quarter end. It is a new, quantified vendor-financing arrangement for capex, which is the WORSE leg as read in run 1; whether it is "new or larger" than the Investor Day bridge is still the open question for Nigel. The 10-Q's six-month capex (59,324m) and OCF (29,510m) less FQ1 match the release's FQ2 figures, so the capex and FCF bars are unchanged.
