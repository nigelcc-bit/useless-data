"""Descriptive checks behind RESULTS.md v2 (25 Dec 2026, see REVISIONS.md). No pre-registered rule is re-run or changed.

1. Splits the change in (OCF - capex - SBC) / net income into its three ratios, drops one company at a time,
   and asks what the fall would be if only capex had changed.
2. Repeats the Phase 1 split for every start week from 3 Jan 2025.

Usage, from the study directory: python src/v2_checks.py
Reads data/raw and outputs/phase2a_ttm_by_company.csv; writes outputs/v2_cash_split.csv and outputs/v2_start_weeks.csv.
"""
from __future__ import annotations

import pandas as pd

from common import END, OUT, PEAK_FROM, RECON, weekly_panel
from phase1_split import classify, legs
from phase2a_quality import top15_weights

MIN_FALL_LP = 0.20  # start weeks with at least this log fall in the Growth P/E get the headline range


def cash_split() -> pd.DataFrame:
    m = pd.read_csv(OUT / "phase2a_ttm_by_company.csv")
    new, old = (m[m.period == p].set_index("ticker") for p in ("latest", "year_earlier"))
    names = new.fcf_sbc_to_ni.dropna().index.intersection(old.fcf_sbc_to_ni.dropna().index)
    new, old, w = new.loc[names], old.loc[names], top15_weights().reindex(names)

    def mean(s, ww):
        return 100 * float((s.reindex(ww.index) * ww).sum() / ww.sum())

    def row(case, ww):
        r = {f"{c}_pts": sg * (mean(new[c] / new.ni, ww) - mean(old[c] / old.ni, ww))
             for c, sg in (("ocf", 1), ("capex", -1), ("sbc", -1))}
        return {"case": case, "names": len(ww), **r, "total_pts": sum(r.values())}

    rows = [row("all 12 names", w)] + [row(f"without {t}", w.drop(t)) for t in names]
    r = {f"{c}_pts": sg * 100 * float((new[c] * w).sum() / (new.ni * w).sum() - (old[c] * w).sum() / (old.ni * w).sum())
         for c, sg in (("ocf", 1), ("capex", -1), ("sbc", -1))}
    rows.append({"case": "ratio of weighted sums", "names": len(w), **r, "total_pts": sum(r.values())})
    d = -mean((new.capex - old.capex) / old.ni, w)  # profit, operating cash and stock pay held at year-earlier dollars
    rows.append({"case": "only capex dollars change", "names": len(w), "ocf_pts": 0.0, "capex_pts": d, "sbc_pts": 0.0, "total_pts": d})
    return pd.DataFrame(rows)


def start_weeks() -> pd.DataFrame:
    p, rows = weekly_panel(), []
    for s in p.loc[PEAK_FROM:].index[:-1]:
        g, v = legs(p, "g", "eps_b_g", s, END, RECON), legs(p, "v", "eps_b_v", s, END, RECON)
        gap = g["total_lp"] - v["total_lp"]
        rows.append(dict(start=s.date(), growth_pe=g["pe_start"], fall_lp=-100 * g["total_lp"], eps_share=g["eps_share"],
                         price_share=g["price_share"], classification=classify(g)[0],
                         crossing_eps_share=(g["eps_lp"] - v["eps_lp"]) / gap, fall_at_least_20lp=g["total_lp"] <= -MIN_FALL_LP))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    c, s = cash_split(), start_weeks()
    c.to_csv(OUT / "v2_cash_split.csv", index=False, float_format="%.4f")
    s.to_csv(OUT / "v2_start_weeks.csv", index=False, float_format="%.4f")
    b = s[s.fall_at_least_20lp]
    print(c.round(1).to_string(index=False))
    print(f"start weeks {len(s)}, not earnings-driven {(s.classification != 'earnings-driven').sum()}")
    print(f"fall of 20+ log points: {len(b)}, not earnings-driven {(b.classification != 'earnings-driven').sum()}, "
          f"crossing EPS share {b.crossing_eps_share.min():.0%} to {b.crossing_eps_share.max():.0%}")
    print(b[b.classification != "earnings-driven"].to_string(index=False))
