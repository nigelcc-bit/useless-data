"""Pass files -> codes -> agreement -> data/capex_guidance_ledger.csv.

The two raw pass files are never edited. Two Alphabet actuals that no call states are filled for
both passes from Alphabet's 10-K cash flow statement. Disagreements are settled in
data/coding/resolutions.csv, each by quoting a codebook rule.

    python -m src.build_ledger
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .coding import code_row, cohen_kappa
from .config import DATA, DOCS

K = ["reporter", "report_date", "target_fy"]
C = DATA / "coding"
FIELDS = ["statement_type", "low", "high", "midpoint", "prior_midpoint", "base_prev", "direction", "prior_source", "quote_under_15_words", "notes"]


def load_pass(p: str) -> pd.DataFrame:
    d = pd.concat([pd.read_csv(C / f"pass_{p}_{g}.csv", keep_default_na=False, na_values=[""]) for g in ("msft_googl", "amzn_meta", "c9")])
    d["target_fy"] = d["target_fy"].astype(str)
    d["statement_type"] = d["statement_type"].astype(str)
    fa = C / "googl_actuals.csv"
    act = pd.read_csv(fa).set_index("fy")["capex_bn"] if fa.exists() else pd.Series(dtype=float)
    f = (d["reporter"] == "GOOGL") & (d["statement_type"] == "F")
    for i in np.flatnonzero(f):
        y = int(d["target_fy"].iloc[i])
        for col, yr in (("prior_midpoint", y - 1), ("base_prev", y - 2)):
            if pd.isna(d[col].iloc[i]) and yr in act.index:
                d.iloc[i, d.columns.get_loc(col)] = act[yr]
    d["code"] = [code_row(r) for _, r in d.iterrows()]
    return d.set_index(K).sort_index()


def main():
    a, b = load_pass("A"), load_pass("B")
    assert a.index.equals(b.index), "passes cover different rows"
    ca, cb = a["code"].fillna(9).astype(int), b["code"].fillna(9).astype(int)
    po, kap = cohen_kappa(ca, cb)
    pt, kt = cohen_kappa(a["statement_type"], b["statement_type"])
    dis = a.index[ca != cb]
    res = pd.read_csv(C / "resolutions.csv", keep_default_na=False).set_index(K) if (C / "resolutions.csv").exists() else pd.DataFrame()
    rel = pd.read_csv(DATA / "raw" / "releases_from_feeds.csv").set_index(["reporter", "report_date"])
    idx = pd.read_csv(C / "document_index.csv").set_index(["reporter", "report_date"])
    url = lambda n: (DATA / "raw" / "docs" / f"{n}.url").read_text().strip() if (DATA / "raw" / "docs" / f"{n}.url").exists() else ""  # noqa: E731
    rows = []
    for k in a.index:
        s, use, note = a.loc[k], "A", ""
        final = s["code"]
        if k in dis:
            if not len(res) or k not in res.index:
                print("UNRESOLVED", k, "A:", a.loc[k, "statement_type"], ca[k], "B:", b.loc[k, "statement_type"], cb[k])
                continue
            r = res.loc[k]
            use, note = r["use_pass"], f"; resolved: {r['rule_quoted']}"
            s = a.loc[k] if use == "A" else b.loc[k]
            final = s["code"]
        files = idx.loc[(k[0], k[1]), "files"].split(";")
        rows.append({"reporter": k[0], "report_date": k[1], "release_time_et": "", "accession_or_url": " ".join(url(f) for f in files),
                     "target_fy": k[2], "statement_type": s["statement_type"], "low": s["low"], "high": s["high"], "midpoint": s["midpoint"],
                     "prior_midpoint": s["prior_midpoint"], "base_prev": s["base_prev"], "direction": s["direction"],
                     "prior_source_url": " ".join(url(f.strip().removesuffix(".txt")) for f in str(s["prior_source"] if pd.notna(s["prior_source"]) else "").replace(",", ";").split(";") if f.strip()),
                     "code_A": a.loc[k, "code"], "code_B": b.loc[k, "code"], "code_final": final,
                     "quote_under_15_words": s["quote_under_15_words"], "notes": str(s["notes"] if pd.notna(s["notes"]) else "") + note})
    L = pd.DataFrame(rows).sort_values(["report_date", "reporter", "target_fy"])
    L.to_csv(DATA / "capex_guidance_ledger.csv", index=False)
    out = {"rows": len(a), "agreement_code": po, "kappa_code": kap, "agreement_type": pt, "kappa_type": kt, "disagreements": len(dis)}
    (DOCS / "capex_agreement.json").write_text(json.dumps(out, indent=2) + "\n")
    print(out)
    return a, b, dis


if __name__ == "__main__":
    a, b, dis = main()
    for k in dis:
        print("\n", k)
        for n, d in (("A", a), ("B", b)):
            print(n, {c: d.loc[k, c] for c in ["statement_type", "midpoint", "prior_midpoint", "base_prev", "direction", "code", "quote_under_15_words", "notes"]})
