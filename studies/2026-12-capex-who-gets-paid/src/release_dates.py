"""Release calendar from company sources: data/releases.csv (sample) and data/early_report_dates.csv (2016-2022).

    python -m src.release_dates
"""
from __future__ import annotations

import datetime as dt
import json
import re
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from .config import DATA, SAMPLE_END, SAMPLE_START

UA = {"User-Agent": "useless-data research script"}
MSFT = "https://www.microsoft.com/en-us/investor/earnings/fy-{y}-q{q}/press-release-webcast"


def msft_dates() -> list[dict]:
    d = DATA / "raw" / "msft" / "rel"
    d.mkdir(parents=True, exist_ok=True)

    def one(a):
        y, q = a
        f, u = d / f"{y}-q{q}.html", MSFT.format(y=y, q=q)
        if not f.exists():
            f.write_text(requests.get(u, headers=UA, timeout=45).text, encoding="utf8")
        t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", f.read_text(encoding="utf8")).replace("\xa0", " ").replace("&nbsp;", " "))
        m = re.search(r"REDMOND, Wash\.?[^A-Za-z]{1,12}((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.? \d{1,2}, 20\d\d)", t)
        if not m:
            return {"reporter": "MSFT", "report_date": None, "url": u}
        s = m.group(1).replace(".", "")
        for fmt in ("%B %d, %Y", "%b %d, %Y"):
            try:
                return {"reporter": "MSFT", "report_date": dt.datetime.strptime(s, fmt).date().isoformat(), "stamp": "", "url": u}
            except ValueError:
                pass
    with ThreadPoolExecutor(6) as ex:
        return list(ex.map(one, [(y, q) for y in range(2016, 2028) for q in range(1, 5) if (y, q) <= (2027, 1)]))


def feed(name, rep, base, pat) -> list[dict]:
    out = []
    for x in json.loads((DATA / "raw" / "feeds" / name).read_text())["GetPressReleaseListResult"]:
        if re.search(pat, x["Headline"], re.I):
            t = dt.datetime.strptime(x["PressReleaseDate"], "%m/%d/%Y %H:%M:%S")
            out.append({"reporter": rep, "report_date": t.date().isoformat(), "stamp": t.strftime("%H:%M"),
                        "url": base + x["LinkToDetailPage"]})
    return out


def all_releases() -> pd.DataFrame:
    r = msft_dates()
    r += feed("googl_press.json", "GOOGL", "https://abc.xyz", r"Announces (First|Second|Third|Fourth) Quarter")
    r += feed("amzn_press.json", "AMZN", "https://ir.aboutamazon.com", r"Announces (First|Second|Third|Fourth)[- ]Quarter")
    r += feed("meta_press.json", "META", "https://investor.atmeta.com", r"Reports (First|Second|Third|Fourth) Quarter")
    d = pd.DataFrame(r)
    d = d[d["url"].str.contains("2022/Amazon-com-Announces-Second-Quarter-Results/") == False]  # noqa: E712  placeholder page
    return d.drop_duplicates(["reporter", "report_date"]).sort_values(["report_date", "reporter"])


def main():
    d = all_releases()
    print("undated:", d[d["report_date"].isna()][["reporter", "url"]].values.tolist())
    d = d.dropna(subset=["report_date"])
    e = d[(d["report_date"] >= "2016-01-01") & (d["report_date"] <= "2022-12-31")]
    e.to_csv(DATA / "early_report_dates.csv", index=False)
    s = d[(d["report_date"] >= SAMPLE_START) & (d["report_date"] <= SAMPLE_END)]
    print(e.groupby("reporter").size().to_dict(), s.groupby("reporter").size().to_dict(), "events", s["report_date"].nunique())
    s.to_csv(DATA / "raw" / "releases_from_feeds.csv", index=False)
    print(s.groupby("report_date")["reporter"].apply("+".join).to_string())


if __name__ == "__main__":
    main()
