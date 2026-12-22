"""Release dates of companies whose results could clash (gate G5), from their own sites.

    python -m src.clash_sources    # writes data/raw/feeds/clash_company_sites.csv
SEC 8-K times (src.timing) are the main source for US names; this is the cross-check.
"""
from __future__ import annotations

import html
import json
import re
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from .config import DATA

UA = {"User-Agent": "useless-data research script"}
F = DATA / "raw" / "feeds"
LISTS = {"INTC": ("https://www.intc.com/news-events/press-releases?page={}", 60),
         "AMD": ("https://ir.amd.com/news-events/press-releases?page={}", 60),
         "MRVL": ("https://investor.marvell.com/news-events/press-releases?page={}", 40)}


def page(u):
    for _ in range(2):
        try:
            r = requests.get(u, headers=UA, timeout=30)
            if r.status_code == 200:
                return r.text
        except requests.RequestException:
            pass
    return ""


def items(t):
    """(datetime, title) pairs; the date sits before or after the title depending on the site."""
    out = []
    for a in re.findall(r"<article.*?</article>|<li[^>]*>.*?</li>|<tr.*?</tr>", t, re.S):
        d = re.search(r'datetime="([^"]+)"', a)
        h = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", x))).strip() for x in re.findall(r"<a[^>]*>(.*?)</a>", a, re.S)]
        if d and h:
            out.append((d.group(1), max(h, key=len)))
    return out


def main():
    rows = []
    for tk, (u, n) in LISTS.items():
        with ThreadPoolExecutor(8) as ex:
            for t in ex.map(page, [u.format(i) for i in range(1, n + 1)]):
                rows += [(tk, d, h, "company site") for d, h in items(t)]
    for a in json.loads((F / "x_mu.txt").read_text())["GetPressReleaseListResult"]:
        rows.append(("MU", pd.to_datetime(a["PressReleaseDate"]).isoformat(), a["Headline"], "company site"))
    for a in json.loads((F / "x_hynix_wp.txt").read_text()):
        et = pd.Timestamp(a["date_gmt"], tz="UTC").tz_convert("America/New_York").strftime("%Y-%m-%dT%H:%M:%S")
        rows.append(("SKHYNIX", et, html.unescape(a["title"]["rendered"]), a["link"]))
    d = pd.DataFrame(rows, columns=["ticker", "datetime_et", "headline", "source"]).drop_duplicates()
    ok = d["headline"].str.contains(r"(?:reports|announces).*(?:quarter|\dQ\d\d|FY\d\d|fiscal year|2022).*(?:results)|reports.*results.*quarter|Reports Financial Results for 2023, 4Q23|Reports (?:Record )?Results", case=False, regex=True)
    ok &= ~d["headline"].str.contains(r"to report|to announce|conference call|date of|webcast|preliminary", case=False, regex=True)
    d = d[ok & (d["datetime_et"] >= "2023-01-01") & (d["datetime_et"] <= "2026-11-10")].sort_values(["ticker", "datetime_et"])
    d.to_csv(F / "clash_company_sites.csv", index=False)
    print(d.groupby("ticker").agg(n=("headline", "size"), first=("datetime_et", "min")).to_string())
    print(d[d.ticker.isin(["SKHYNIX", "INTC", "AMD"])][["ticker", "datetime_et", "headline"]].to_string(max_colwidth=60))


if __name__ == "__main__":
    main()
