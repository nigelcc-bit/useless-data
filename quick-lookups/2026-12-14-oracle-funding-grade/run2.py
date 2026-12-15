#!/usr/bin/env python3
"""Run 2: score the day-1 return exactly as PREREG.md defines it.

Inputs (all committed): data/ibkr_daily/*.txt, dividends.csv, event_window.csv,
outputs/bars_classified.csv. Prices are IBKR daily closes (PREREG data-source
deviation, 15 Dec 2026). Writes outputs/day1_scoring.json and
outputs/returns_day1.csv. Reruns end to end with no network access.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
D = HERE / "data" / "ibkr_daily"
OUT = HERE / "outputs"
EVENT = "2026-12-15"
IMPLIED_MOVE = 0.149  # MarketChameleon, implied move of record (PREREG)

dates = (D / "dates.txt").read_text().split()


def closes(sym: str) -> np.ndarray:
    v = np.array([float(x) for x in (D / f"{sym}.txt").read_text().strip().split(",")])
    assert len(v) == len(dates), sym
    return v


divs: dict[tuple[str, str], float] = {}
for r in csv.DictReader(open(D / "dividends.csv")):
    divs[(r["symbol"], r["ex_date"])] = float(r["cash_usd"])


def returns(sym: str) -> np.ndarray:
    p = closes(sym)
    d = np.array([divs.get((sym, dt), 0.0) for dt in dates])
    return (p[1:] + d[1:]) / p[:-1] - 1.0  # dated dates[1:]


rd = dates[1:]
assert rd[-1] == EVENT and rd[-2] == "2026-12-14"
est = slice(0, len(rd) - 1)  # 252 days ending 14 Dec 2026
assert len(rd) - 1 == 252

R = {s: returns(s) for s in ["ORCL", "SPY", "IGV", "SMH"]}


def fit(sector: str) -> dict:
    y = R["ORCL"][est]
    m = R["SPY"][est]
    s = R[sector][est] - m
    X = np.column_stack([np.ones_like(m), m, s])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    k = X.shape[1]
    sd = float(np.sqrt(resid @ resid / (len(y) - k)))
    r2 = 1 - float(resid @ resid) / float(((y - y.mean()) ** 2).sum())
    a, bm, bs = (float(b) for b in beta)
    e_m, e_s = R["SPY"][-1], R[sector][-1] - R["SPY"][-1]
    ar = float(R["ORCL"][-1] - (bm * e_m + bs * e_s))  # intercept excluded (PREREG)
    return {"sector_etf": sector, "n_est": int(len(y)), "alpha": a, "b_m": bm, "b_s": bs,
            "r2": r2, "resid_sd": sd, "ar": ar, "z": ar / sd,
            "expected": float(bm * e_m + bs * e_s)}


main = fit("IGV")
rob_smh = fit("SMH")

ew = {r["symbol"]: r for r in csv.DictReader(open(D / "event_window.csv"))}


def day1(sym: str) -> float:
    r = ew[sym]
    return float(r["close_2026_12_15"]) / float(r["close_2026_12_14"]) - 1


r_orcl = day1("ORCL")
r_ndx = day1("NDX")
assert abs(r_orcl - R["ORCL"][-1]) < 1e-12
rob_ndx = r_orcl - r_ndx

bars = {r["bar"]: r for r in csv.DictReader(open(OUT / "bars_classified.csv"))}
funding_score = int(bars["Funding score"]["points"])
funding_score_alt = -1  # alternative reading recorded in run 1 (FUNDING HELD)
eps_dir = int(bars["EPS direction"]["points"])
sgn = lambda x: (x > 0) - (x < 0)


def p1(score: int, ar: float) -> str:
    if score == 0 or ar == 0:
        return "UNTESTABLE"
    return "SUPPORTED-ONCE" if sgn(ar) == sgn(score) else "CONTRADICTED-ONCE"


def p2(score: int, eps: int, ar: float) -> str:
    if score == 0 or eps == 0 or sgn(score) == sgn(eps) or ar == 0:
        return "UNTESTABLE"
    return "SUPPORTED-ONCE" if sgn(ar) == sgn(score) else "CONTRADICTED-ONCE"


ratio = abs(r_orcl) / IMPLIED_MOVE
res = {
    "event": EVENT,
    "price_source": "IBKR get_price_history daily closes (PREREG deviation 15 Dec 2026)",
    "r_orcl_raw": r_orcl,
    "model_igv": main,
    "robustness_smh": rob_smh,
    "robustness_orcl_minus_ndx": rob_ndx,
    "r_ndx": r_ndx,
    "r_qqq": day1("QQQ"),
    "r_spy": day1("SPY"),
    "r_igv": day1("IGV"),
    "r_smh": day1("SMH"),
    "funding_score": funding_score,
    "funding_score_alt": funding_score_alt,
    "eps_direction": eps_dir,
    "P1": p1(funding_score, main["ar"]),
    "P1_alt_reading": p1(funding_score_alt, main["ar"]),
    "P2": p2(funding_score, eps_dir, main["ar"]),
    "P2_alt_reading": p2(funding_score_alt, eps_dir, main["ar"]),
    "P3": "BIGGER" if abs(r_orcl) > IMPLIED_MOVE else "SMALLER",
    "P3_ratio": ratio,
    "noise_flag_abs_z_lt_1": abs(main["z"]) < 1,
    "robustness_sign_flip": {
        "smh": sgn(rob_smh["ar"]) != sgn(main["ar"]),
        "ndx": sgn(rob_ndx) != sgn(main["ar"]),
    },
}
peers = {s: {"r": day1(s), "minus_ndx": day1(s) - r_ndx} for s in ["NVDA", "AVGO", "MU", "CRWV", "AMD"]}
res["peers"] = peers

(OUT / "day1_scoring.json").write_text(json.dumps(res, indent=2) + "\n")
with open(OUT / "returns_day1.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["symbol", "close_2026_12_14", "close_2026_12_15", "return_pct", "minus_ndx_pct", "role"])
    roles = {"ORCL": "event", "SPY": "market", "IGV": "sector (scored)", "SMH": "sector (robustness)",
             "NDX": "robustness", "QQQ": "NDX check", "NVDA": "peer", "AVGO": "peer", "MU": "peer",
             "CRWV": "peer", "AMD": "peer"}
    for s, role in roles.items():
        r = day1(s)
        w.writerow([s, ew[s]["close_2026_12_14"], ew[s]["close_2026_12_15"], f"{100*r:.2f}",
                    "" if s in ("NDX",) else f"{100*(r - r_ndx):.2f}", role])

print(json.dumps({k: res[k] for k in ["r_orcl_raw", "P1", "P1_alt_reading", "P2", "P2_alt_reading", "P3", "P3_ratio"]}, indent=1))
print("IGV model:", {k: round(v, 4) if isinstance(v, float) else v for k, v in main.items()})
print("SMH model:", {k: round(v, 4) if isinstance(v, float) else v for k, v in rob_smh.items()})
print("ORCL-NDX:", round(rob_ndx, 4), "NDX", round(r_ndx, 4), "QQQ", round(res["r_qqq"], 4))
print("peers:", {k: (round(v["r"] * 100, 2), round(v["minus_ndx"] * 100, 2)) for k, v in peers.items()})
