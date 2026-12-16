"""P1 live check (not a test): the 9 Dec 2026 FOMC decision.

PREREG P1: record the one-day dDGS2, dDGS10, dACMTP10 and dACMRNY10 when ACM publishes the
date, and compare with the H5a slope. One observation, no inference. NOTE.md trigger 4:
fires if the D1 share (PREREG deviation D1: |dTP10| / (|dTP10| + |dRNY10|), ACM) is above
0.5 with dACMTP10 the same sign as the 10-year change.

The frozen files in data/raw/ stop at 2026-11-17 (ACM) and 2026-11-19 (FRED) and are not
edited. The refresh lives in data/raw/<refresh>/ (see data/MANIFEST.md):
  acm_daily.csv   NY Fed ACMTermPremium.xls, sheet "ACM Daily", same layout as the frozen file
  fred_p1.csv     DGS10, DGS2, DFII10, T10YIE
  fred_kw_p1.csv  THREEFY10, THREEFYTP10 (Kim-Wright, secondary)

    python -m src.live_p1 [--refresh refresh_2026-12-14]
"""
from __future__ import annotations

import argparse
import json
import sys

import pandas as pd

from src import load
from src.common import BP, OUT, log_run

DAY = pd.Timestamp("2026-12-09")


def one_day(s: pd.Series, d: pd.Timestamp) -> tuple[float, str]:
    """Change on d versus the previous published date of the same series, in bp."""
    s = s.dropna()
    if d not in s.index:
        raise KeyError(d)
    i = s.index.get_loc(d)
    return float((s.iloc[i] - s.iloc[i - 1]) * BP), str(s.index[i - 1].date())


def _csv(path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["date"]).set_index("date")
    return df.astype(float)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", default="refresh_2026-12-14")
    args = ap.parse_args()
    raw = load.RAW / args.refresh
    a = load.acm(raw)
    if DAY not in a["ACMTP10"].dropna().index:
        print(f"ACM has not published {DAY.date()} yet (last date {a['ACMTP10'].dropna().index.max().date()}).")
        return 1
    f = _csv(raw / "fred_p1.csv")
    out: dict = {"day": str(DAY.date()), "refresh": args.refresh,
                 "acm_last_date": str(a["ACMTP10"].dropna().index.max().date())}
    series = [("dgs2", f["DGS2"]), ("dgs10", f["DGS10"]), ("dfii10", f["DFII10"]), ("t10yie", f["T10YIE"]),
              ("acm_y10", a["ACMY10"]), ("acm_tp10", a["ACMTP10"]), ("acm_rny10", a["ACMRNY10"])]
    for k, s in series:
        out[f"d_{k}"], out[f"prev_date_{k}"] = one_day(s, DAY)

    # ACM decomposition and trigger 4 (PREREG D1 definition)
    tp, rny = out["d_acm_tp10"], out["d_acm_rny10"]
    out["acm_identity_residual"] = out["d_acm_y10"] - tp - rny
    out["d1_share"] = abs(tp) / (abs(tp) + abs(rny))
    out["tp_same_sign_as_dgs10"] = bool(tp * out["d_dgs10"] > 0)
    out["tp_same_sign_as_acm_y10"] = bool(tp * out["d_acm_y10"] > 0)
    out["trigger4_fired"] = bool(out["d1_share"] > 0.5 and out["tp_same_sign_as_dgs10"]
                                 and out["tp_same_sign_as_acm_y10"])
    # Reported for comparison only (not the pre-registered definition)
    out["ratio_tp_over_dgs10"] = abs(tp) / abs(out["d_dgs10"]) if out["d_dgs10"] else None
    out["ratio_tp_over_acm_y10"] = abs(tp) / abs(out["d_acm_y10"]) if out["d_acm_y10"] else None
    out["gap_dgs10_minus_acm_y10"] = out["d_dgs10"] - out["d_acm_y10"]

    # Model-free cross-check: real + breakeven
    out["real_plus_be_residual"] = out["d_dgs10"] - out["d_dfii10"] - out["d_t10yie"]

    # H5a comparison
    fit = json.loads((OUT / "h5a_fit.json").read_text())
    h = fit["H5a"]
    out["h5a_fitted_d_acm_tp10"] = h["alpha"] + h["beta"] * out["d_dgs2"]
    out["h5a_residual"] = tp - out["h5a_fitted_d_acm_tp10"]
    out["h5b_bench_mean_d1"] = fit["H5b"]["bench_mean_d1"]

    # Kim-Wright (secondary), if published for the day
    kw = _csv(raw / "fred_kw_p1.csv")
    kw_last = kw["THREEFYTP10"].dropna().index.max()
    out["kw_last_date"] = str(kw_last.date())
    if DAY in kw["THREEFYTP10"].dropna().index:
        out["d_kw_y10"], _ = one_day(kw["THREEFY10"], DAY)
        out["d_kw_tp10"], _ = one_day(kw["THREEFYTP10"], DAY)
        out["d_kw_rny10"] = out["d_kw_y10"] - out["d_kw_tp10"]
        out["kw_d1_share"] = abs(out["d_kw_tp10"]) / (abs(out["d_kw_tp10"]) + abs(out["d_kw_rny10"]))
    else:
        out["kw_available"] = False

    (OUT / "live_p1.json").write_text(json.dumps(out, indent=2))
    for k, v in out.items():
        print(f"{k:>28}: {v}")
    print("One observation, no inference.")
    log_run("src/live_p1.py", {"day": str(DAY.date()), "refresh": args.refresh},
            {k: out[k] for k in ("d_dgs10", "d_acm_tp10", "d_acm_rny10", "d1_share", "trigger4_fired")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
