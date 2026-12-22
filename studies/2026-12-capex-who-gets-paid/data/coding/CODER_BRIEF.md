# Coder brief (both passes received exactly this text)

You are one of two independent coders. Read `docs/capex_codebook.md` first and follow it literally. The other coder must not influence you: do not open any file in `data/coding/` other than this brief and `document_index.csv`.

**Allowed sources only:** `data/raw/excerpts/<name>.txt` (keyword excerpts) and, when an excerpt lacks context or a needed actual, the full text `data/raw/docs/<name>.txt`. Names are in the `files` column of `data/coding/document_index.csv`. No web access, no price data, no other repository files, no knowledge of how any stock reacted. If you remember a number that is not in the documents, do not use it.

Work through the reports of your assigned reporters in date order, so that every "last statement" comes from the documents. Reports with `in_sample = False` are for baselines and actuals only: do not write rows for them. Write rows for every report with `in_sample = True`.

Output one CSV with this header, one row per reporter, report and target fiscal year:

`reporter,report_date,target_fy,statement_type,low,high,midpoint,prior_midpoint,base_prev,direction,prior_source,quote_under_15_words,notes`

- `statement_type`: R, F, Q, N or NA. Do NOT write codes; a script computes them.
- Numbers in USD billions, no symbols. `low`/`high`/`midpoint` for R and F (a point has low = high = midpoint).
- Type R: `prior_midpoint` = last midpoint for the same target year. Type F: `prior_midpoint` = preceding fiscal year's actual (or latest guide if unfinished), `base_prev` = the year before that. If an actual needed for Type F is not in the documents, search the other full texts first (earlier and later reports of the same company may state it); if it still cannot be found write statement_type F, leave the cell empty and say so in `notes`.
- Type Q: `direction` = higher, lower, same or unclear.
- `prior_source` = file name that the prior figure or prior statement came from.
- `quote_under_15_words`: exact words from the document, at most 14 words. For Type N leave it empty.
- `notes`: rule number used (R, F, Q, N, C1 to C8), any sum you did, any next-quarter guidance, any doubt. Use semicolons, not commas.

Quote CSV fields that contain commas. When finished, reload your CSV with pandas, check that every in-sample report of your reporters has its main target year row, and that every quote is found verbatim in the named document.
