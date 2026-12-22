"""Minimal SEC EDGAR client (www.sec.gov only), cached to data/raw/sec/ (git-ignored).

The User-Agent is read from the environment variable SEC_USER_AGENT. No contact address is ever
written to this repository.
"""
from __future__ import annotations

import hashlib
import html
import os
import re
import time

import requests

from .config import DATA

RAW = DATA / "raw" / "sec"
LIST = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={cik}&type=8-K&dateb=&owner=include"
        "&start={start}&count=100&output=atom")


def contact() -> str:
    return os.environ.get("SEC_USER_AGENT", "").strip()


def get(url: str) -> str:
    f = RAW / (hashlib.sha1(url.encode()).hexdigest()[:16] + ".html")
    if f.exists():
        return f.read_text(encoding="utf8")
    code = None
    for k in range(4):
        r = requests.get(url, headers={"User-Agent": contact()}, timeout=60)
        time.sleep(0.25)
        code = r.status_code
        if code == 200:
            RAW.mkdir(parents=True, exist_ok=True)
            f.write_text(r.text, encoding="utf8")
            return r.text
        if code in (403, 404):
            break
        time.sleep(2 ** k)
    raise RuntimeError(f"HTTP {code} from {url}")


def parse_list(x: str) -> tuple[str, list[dict]]:
    def g(tag, s):
        m = re.search(rf"<{tag}>(.*?)</{tag}>", s, re.S)
        return html.unescape(m.group(1)).strip() if m else ""
    out = [{"accession": g("accession-number", e), "filed": g("filing-date", e), "type": g("filing-type", e),
            "items": g("items-desc", e), "href": g("filing-href", e)} for e in re.findall(r"<entry>.*?</entry>", x, re.S)]
    return g("conformed-name", x), out


def list_8k(cik: str, since: str) -> tuple[str, list[dict]]:
    """(company name, 8-K filings newest first) back to `since`."""
    name, out, start = "", [], 0
    while True:
        n, page = parse_list(get(LIST.format(cik=cik, start=start)))
        name = name or n
        out += page
        if len(page) < 100 or page[-1]["filed"] < since:
            return name, out
        start += 100


def parse_accepted(x: str) -> str:
    """Acceptance time as EDGAR shows it (US Eastern), 'YYYY-MM-DD HH:MM:SS'."""
    m = re.search(r"Accepted\s*</div>\s*<div[^>]*>\s*(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)", x)
    return m.group(1) if m else ""


def accepted(href: str) -> str:
    return parse_accepted(get(href))
