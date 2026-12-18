#!/usr/bin/env python3
"""Run 1: classify the frozen PREREG bars from data/actuals_fq2fy27.csv.

No price data is used. The funding bar is a judgement on verbatim quotes
(data/funding_quotes.md) and is passed in as FUNDING below; change it only
after Nigel's review, and record why.
"""
import csv
from pathlib import Path

HERE = Path(__file__).parent
a = {r["metric"]: r["value"] for r in csv.DictReader(open(HERE / "data/actuals_fq2fy27.csv"))}

eps = float(a["non_gaap_diluted_eps"])
capex_bn = -float(a["capex_cash_quarter"]) / 1000
fcf_bn = float(a["fcf_quarter_ocf_minus_capex"]) / 1000
ocf_bn = float(a["operating_cash_flow_quarter"]) / 1000
assert abs((ocf_bn - capex_bn) - fcf_bn) < 0.002, "FCF must equal OCF minus capex"
rpo, rpo_prev = float(a["rpo"]), 664.0

eps_cls = "BEAT" if eps >= 1.93 else "MISS" if eps <= 1.85 else "IN LINE"
capex_cls = "CAPEX HOT" if capex_bn > 26 else "CAPEX CONTAINED" if capex_bn <= 22 else "NEUTRAL"
fcf_cls = "FCF BETTER" if fcf_bn > -12 else "FCF WORSE" if fcf_bn < -17 else "IN LINE"
FUNDING = "FUNDING WORSE"          # see data/funding_quotes.md, PENDING NIGEL REVIEW
FUNDING_ALT = "FUNDING HELD"       # alternative reading recorded there

pts = {"FUNDING HELD": 1, "FUNDING WORSE": -1, "UNCLEAR": 0,
       "CAPEX CONTAINED": 1, "CAPEX HOT": -1, "NEUTRAL": 0,
       "FCF BETTER": 1, "FCF WORSE": -1, "IN LINE": 0}
score = pts[FUNDING] + pts[capex_cls] + pts[fcf_cls]
score_alt = pts[FUNDING_ALT] + pts[capex_cls] + pts[fcf_cls]
eps_dir = {"BEAT": 1, "MISS": -1, "IN LINE": 0}[eps_cls]

rows = [
    ("EPS", f"{eps:.2f}", "BEAT >= 1.93; MISS <= 1.85 (bar 1.89)", eps_cls, eps_dir, "scored (EPS direction)"),
    ("Capex (cash, quarter, USD bn)", f"{capex_bn:.3f}", "HOT > 26; CONTAINED <= 22 (bar 22)", capex_cls, pts[capex_cls], "scored"),
    ("FCF = OCF - capex (USD bn)", f"{fcf_bn:.3f}", "BETTER > -12; WORSE < -17 (bar -14.4)", fcf_cls, pts[fcf_cls], "scored"),
    ("Outside funding", "see data/funding_quotes.md", "PREREG outside-funding rule", FUNDING, pts[FUNDING],
     f"scored; PENDING NIGEL REVIEW; alternative {FUNDING_ALT} gives score {score_alt:+d}"),
    ("Capex guide FY27 (USD bn)", a["fy27_capex_guide"], "90-95 guide", "held", "", "recorded, not scored"),
    ("RPO (USD bn)", f"{rpo:.0f}", "664 at end FQ1",
     f"{rpo - rpo_prev:+.0f}bn q/q ({(rpo / rpo_prev - 1) * 100:+.1f}%)", "", "descriptive, not scored"),
    ("Funding score", f"{score:+d}", "range -3 to +3", "", score, f"alternative reading {score_alt:+d}"),
    ("EPS direction", f"{eps_dir:+d}", "", eps_cls, eps_dir, "P2 testable if signs differ"),
]
(HERE / "outputs").mkdir(exist_ok=True)
with open(HERE / "outputs/bars_classified.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["bar", "actual", "threshold", "classification", "points", "note"])
    w.writerows(rows)
for r in rows:
    print(" | ".join(map(str, r)))
