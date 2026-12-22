"""Acceptance times of earnings 8-Ks (item 2.02) from SEC EDGAR, for gates G1 and G5.

Run from the study folder, with your own contact in the environment variable SEC_USER_AGENT:

    SEC_USER_AGENT="<name> <email>" python3 -m src.timing

Needs only pandas and requests. Writes data/sec_8k_202.csv. The contact is sent to www.sec.gov in
the request header; it is never printed or written to a file.
"""
from __future__ import annotations

import sys
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from .config import DATA
from .sec import accepted, contact, list_8k

FROM, TO = "2022-12-15", "2026-11-10"
# ticker -> (CIK, word that must appear in the EDGAR company name)
COMPANIES = {"MSFT": ("789019", "MICROSOFT"), "GOOGL": ("1652044", "ALPHABET"), "AMZN": ("1018724", "AMAZON"),
             "META": ("1326801", "META"), "MU": ("723125", "MICRON"), "SNDK": ("2023554", "SANDISK"),
             "WDC": ("106040", "WESTERN DIGITAL"), "NVDA": ("1045810", "NVIDIA"), "AVGO": ("1730168", "BROADCOM"),
             "MRVL": ("1835632", "MARVELL"), "AMD": ("2488", "ADVANCED MICRO"), "INTC": ("50863", "INTEL")}


def main() -> int:
    if not contact():
        print("SEC_USER_AGENT is not set. SEC refuses scripts that do not state a contact.", file=sys.stderr)
        return 2
    rows = []
    for tk, (cik, word) in COMPANIES.items():
        name, filings = list_8k(cik, since=FROM)
        if word not in name.upper():
            print(f"{tk}: CIK {cik} is '{name}', expected '{word}'. Stopped; nothing written.", file=sys.stderr)
            return 1
        rows += [{"ticker": tk, **f} for f in filings if "2.02" in f["items"] and FROM <= f["filed"] <= TO]
    d = pd.DataFrame(rows, columns=["ticker", "accession", "filed", "type", "items", "href"])
    with ThreadPoolExecutor(2) as ex:                     # about 5 requests a second; SEC allows 10
        d["accepted"] = list(ex.map(accepted, d["href"]))
    d.sort_values(["ticker", "accepted"]).to_csv(DATA / "sec_8k_202.csv", index=False)
    print(d.groupby("ticker").size().to_string())
    print(f"{len(d)} filings, {int((d['accepted'] == '').sum())} without an acceptance time -> data/sec_8k_202.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
