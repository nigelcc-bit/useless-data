"""Step 0: CFTC Traders in Financial Futures (futures only), dataset gpe5-46if, publicreporting.cftc.gov.

Pulls every row for E-mini S&P 500 (code 13874A), E-mini Nasdaq-100 (209742) and the micros
(13874U, 209747; robustness only) from 2014-01-01, so the 156-week trailing sd exists at the 2018
episode highs. Names change in Feb 2022 ("E-MINI S&P 500 STOCK INDEX" -> "E-MINI S&P 500";
"NASDAQ-100 STOCK INDEX (MINI)" -> "NASDAQ MINI") while the contract code stays the same; the
splice table is written to data/raw/cftc_splice_table.csv. Raw rows are saved unedited.
"""
from __future__ import annotations

import csv
import hashlib
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
URL = "https://publicreporting.cftc.gov/resource/gpe5-46if.json"
CODES = ["13874A", "209742", "13874U", "209747"]


def main():
    where = ("(" + " OR ".join(f"cftc_contract_market_code='{c}'" for c in CODES) + ") "
             "and report_date_as_yyyy_mm_dd >= '2014-01-01'")
    rows, off = [], 0
    while True:
        r = requests.get(URL, params={"$where": where, "$limit": 5000, "$offset": off,
                                      "$order": "report_date_as_yyyy_mm_dd,cftc_contract_market_code"}, timeout=120)
        r.raise_for_status()
        b = r.json()
        rows += b
        if len(b) < 5000:
            break
        off += 5000
    df = pd.DataFrame(rows)
    name = "cftc_tff_futures_es_nq_2014_now.csv"
    df.to_csv(RAW / name, index=False)
    sp = (df.groupby(["cftc_contract_market_code", "market_and_exchange_names"])["report_date_as_yyyy_mm_dd"]
          .agg(["min", "max", "count"]).reset_index())
    sp.to_csv(RAW / "cftc_splice_table.csv", index=False)
    sha = hashlib.sha256((RAW / name).read_bytes()).hexdigest()
    with (RAW / "MANIFEST.csv").open("a", newline="") as f:
        csv.writer(f).writerow([name, URL + "?$where=" + where, datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                len(df), df["report_date_as_yyyy_mm_dd"].min()[:10],
                                df["report_date_as_yyyy_mm_dd"].max()[:10], sha])
    print(len(df)); print(sp.to_string())
    print([c for c in df.columns if "lev_money" in c][:8])


if __name__ == "__main__":
    main()
