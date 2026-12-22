"""Writes the spot-check sheet, the 20-day price-check list and the raw-file manifest.

    python -m src.write_docs
"""
from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd

from .config import DATA, DOCS, SEED
from .prices import PriceStore


def main():
    L = pd.read_csv(DATA / "capex_guidance_ledger.csv")
    s = L.sample(10, random_state=SEED).sort_values(["report_date", "reporter"])
    o = ["# Spot check: 10 random ledger rows", "", f"Drawn with seed {SEED} from {len(L)} rows. For Nigel to check by hand: open the source, find the quote, apply the codebook, tick or correct.", ""]
    for i, (_, r) in enumerate(s.iterrows(), 1):
        nums = ", ".join(f"{n} {r[n]:g}" for n in ("midpoint", "prior_midpoint", "base_prev") if pd.notna(r[n]))
        o += [f"**{i}. {r['reporter']} {r['report_date']}, target {r['target_fy']}**", "",
              f"- Type {r['statement_type']}{', ' + nums if nums else ''}{', direction ' + str(r['direction']) if pd.notna(r['direction']) else ''}. Code: **{r['code_final']:+.0f}**",
              f"- Quote: {'\"' + str(r['quote_under_15_words']) + '\"' if pd.notna(r['quote_under_15_words']) else 'none (no full-year statement found)'}",
              f"- Source: {r['accession_or_url']}", "- [ ] agrees  [ ] does not agree, because:", ""]
    (DOCS / "capex_signal_spotcheck.md").write_text("\n".join(o))

    st = PriceStore(pd.read_csv(DATA / "releases.csv")["report_date"].unique())
    ok = [i for i in range(1, len(st.days)) if not st.guarded[i] and st.days[i] >= pd.Timestamp("2023-01-01")]
    pick = sorted(np.random.default_rng(SEED).choice(ok, 20, replace=False))
    rows = []
    for tk in ("TXN", "ADI"):
        q = json.loads((DATA / "raw" / "prices" / f"yahoo_{tk}.json").read_text())["chart"]["result"][0]
        c = pd.Series(q["indicators"]["quote"][0]["close"], index=pd.to_datetime(q["timestamp"], unit="s").normalize())
        rows.append(c.reindex(st.days[pick]).round(2).rename(f"{tk}_yahoo_close"))
    t = pd.concat(rows, axis=1).rename_axis("date")
    t["TXN_second_source"] = t["ADI_second_source"] = ""
    if not (DATA / "price_check_days.csv").exists():     # never overwrite a completed check
        t.to_csv(DATA / "price_check_days.csv")

    man = []
    for f in sorted((DATA / "raw").rglob("*")):
        if f.is_file() and f.suffix in (".html", ".json", ".pdf") and "/docs/" in str(f) + "/" or f.parent.name in ("prices", "feeds") and f.suffix == ".json":
            u = f.with_suffix(".url")
            man.append({"file": str(f.relative_to(DATA)), "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "bytes": f.stat().st_size,
                        "source_url": u.read_text().strip() if u.exists() else "", "pull_date": "2026-12-22"})
    pd.DataFrame(man).to_csv(DATA / "raw_manifest.csv", index=False)
    print(len(man), "raw files in manifest;", t.isna().sum().to_dict())


if __name__ == "__main__":
    main()
