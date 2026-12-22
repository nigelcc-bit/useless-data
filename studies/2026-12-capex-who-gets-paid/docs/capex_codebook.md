# Capex signal codebook

Fixed before either coding pass. It copies the rules of `PREREG.md` section 3 and settles the cases those rules leave open (marked **C1** to **C8**). No price, return or news reaction may be opened while coding.

## Rows

One row per reporter, report and target fiscal year.

- **C1, main target year.** Every report gets exactly one row for its main year: the fiscal year in progress, or, in a year-end report, the fiscal year that has just begun (AMZN, GOOGL, META in Jan/Feb; MSFT in July). If nothing is said about it for the full year, the row is Type N.
- **C2, other years.** Add a row for any other fiscal year only if the report makes a statement about that year's total capex or its growth.
- "Total capex" means the company-wide figure. Remarks about a segment, a product or one quarter are not full-year statements; put next-quarter guidance in `notes`.

## Statement types, first match wins

| Type | When | Code |
|---|---|---|
| **R** | A number (range, point, or growth rate that fixes a number) for a target year that already had a number, same definition | New midpoint vs last midpoint: more than 1% up is +1, more than 1% down is -1, otherwise 0 |
| **F** | The first number for a target year | (New midpoint - preceding year) compared with (preceding year - year before it). More than 10% larger is +1, more than 10% smaller is -1, otherwise 0 |
| **Q** | Words only | Explicitly higher than the company's last statement for that year is `higher`; explicitly lower is `lower`; reaffirmed is `same`; otherwise `unclear`. Growth in general ("capex will increase") is `unclear` unless it changes an earlier statement |
| **N** | No full-year statement | 0 |
| **NA** | The definition changed and no like-for-like figure exists, or no primary source could be read | NA |

- "About X", "at least X", "more than X" all use X. A narrowed range is coded on its midpoint.
- **C3, first number mid-year.** If earlier statements for that year were words only, the first number is Type F whenever it arrives. The preceding year is its reported actual, or its latest guide if unfinished.
- **C4, implied totals.** A statement counts as a number if the full-year total is fully fixed by figures the company states in the same report: for example "this quarter's $X is representative of the full year" (4 x X), or actual spend to date plus stated spend for the remaining quarters. Write the sum in `notes`. If any piece is vague, it is Type Q.
- **C5, words after a number.** If a year already has a number and the company only reaffirms it in words, use Type R with the same midpoint. If it only says "higher than we said" with no number, use Type Q.
- **C6, comparison of growth.** A statement that next year's growth (dollar or rate) will be larger or smaller than this year's is general growth, so `unclear`, unless it is explicitly stronger or weaker than the company's own earlier statement about that same year.
- **C7, definitions.** META: including principal payments on finance leases. MSFT: including finance leases. GOOGL: reported purchases of property and equipment. AMZN: cash capex, purchases of property and equipment net of proceeds from sales and incentives. Actuals must use the same definition as the guide.
- **C8, baseline.** The first in-sample report of a year is compared with the company's last statement before the sample, taken from the 2022 documents.

- **C9, calendar-year numbers (added 22 Dec 2026 after both passes, before any event return was computed).** A company whose fiscal year is not the calendar year may give a number for a calendar year. That is a full-year statement for its own target year, written `CY2026`, and is coded by the same rules, separately from the fiscal-year rows. If the company gives a like-for-like comparison across a definition change, use it: the code is that comparison, and the re-stated figure becomes the next prior. Reason: both coders recorded Microsoft's calendar-2026 figures in their notes but wrote no row, because C1 and C2 only named fiscal years.

Reporter code = sign of the sum of its row codes. Event signal = sign of the sum of reporter codes that evening. NA is ignored in both.

## Who and what

The coders are two language-model runs in separate contexts that saw only this codebook and the source documents. They may remember market reactions from training, so the coding is **source-restricted but not truly blind**. These are judgment inputs (`JUDGMENT_CODED_POST_OUTCOME` under `RESEARCH_PROTOCOL.md` rule 8).
