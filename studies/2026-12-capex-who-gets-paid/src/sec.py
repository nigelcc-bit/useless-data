"""Minimal SEC EDGAR client (www.sec.gov only). Polite: about 4 requests a second, cached to data/raw/sec/.

The User-Agent comes from the environment variable SEC_USER_AGENT when it is set. No contact
address is ever written to this repository.
"""
from __future__ import annotations

import hashlib
import os
import re
import time

import requests

from .config import DATA

RAW = DATA / "raw" / "sec"
UA = os.environ.get("SEC_USER_AGENT", "useless-data research script")


def get(url: str) -> str:
    RAW.mkdir(parents=True, exist_ok=True)
    f = RAW / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".html")
    if f.exists():
        return f.read_text(encoding="utf8", errors="ignore")
    for k in range(4):
        r = requests.get(url, headers={"User-Agent": UA}, timeout=60)
        time.sleep(0.25)
        if r.status_code == 200:
            f.write_text(r.text, encoding="utf8")
            return r.text
        if r.status_code in (403, 404):
            break
        time.sleep(2 ** k)
    raise RuntimeError(f"{r.status_code} {url}")


def list_8k(cik: str) -> list[dict]:
    """8-K filings with item 2.02 or 7.01/8.01, newest first, from the browse-edgar atom feed."""
    out, start = [], 0
    while True:
        x = get(f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=8-K&dateb=&owner=include&start={start}&count=100&output=atom")
        ent = re.findall(r"<entry>.*?</entry>", x, re.S)
        for e in ent:
            g = lambda t: (re.search(rf"<{t}>(.*?)</{t}>", e, re.S) or [None, ""])[1]  # noqa: E731
            out.append({"accession": g("accession-number"), "filed": g("filing-date"), "href": g("filing-href"),
                        "items": g("items-desc"), "type": g("filing-type")})
        if len(ent) < 100 or not out or out[-1]["filed"] < "2015-12-01":
            return out
        start += 100


def accepted(href: str) -> str:
    x = get(href)
    m = re.search(r"Accepted</div>\s*<div class=\"info\">([^<]+)<", x)
    return m.group(1).strip() if m else ""
