"""Builds releases.csv, clashes.csv and events.csv, and prints gate G1-G5 and G7 facts.

    python -m src.gates
No event-window return is read. Prices are used only for existence checks and non-event days.
"""
from __future__ import annotations

import json
import re

import numpy as np
import pandas as pd

from .config import CONTROLS, DATA, DOCS, OUTCOMES, ROOT
from .events import build, regression_sample
from .prices import PriceStore, load_levels

F = DATA / "raw" / "feeds"
ALL = ["AVGO", "MRVL", "MU", "NVDA", "SPY", *CONTROLS]


def sec_times() -> pd.DataFrame:
    p = DATA / "sec_8k_202.csv"
    if not p.exists():
        return pd.DataFrame(columns=["ticker", "accepted", "accession", "href"])
    d = pd.read_csv(p)
    d["accepted"] = pd.to_datetime(d["accepted"])     # EDGAR shows Eastern time
    return d


def releases() -> pd.DataFrame:
    """One row per reporter-quarter with the evidence that it came out after 16:00 ET."""
    r = pd.read_csv(DATA / "raw" / "releases_from_feeds.csv", keep_default_na=False)
    notices = {pd.to_datetime(re.sub(r"\.", "", x["after_close"])).date().isoformat(): x["url"]
               for x in json.loads((F / "msft_notices.json").read_text()) if x["after_close"]}
    sec = sec_times()
    rows = []
    for _, x in r.iterrows():
        d, rep, st = x["report_date"], x["reporter"], x["stamp"]
        t, ev, src = "", "", ""
        s = sec[(sec["ticker"] == rep) & (sec["accepted"].dt.strftime("%Y-%m-%d") == d)] if len(sec) else sec
        if len(s):
            t, ev, src = s["accepted"].iloc[0].strftime("%H:%M"), "8-K acceptance time", s["href"].iloc[0]
        elif rep in ("AMZN", "META") and st:
            t, ev, src = st, "company time stamp", x["url"]
        elif rep == "GOOGL" and st not in ("", "00:00"):
            t, ev, src = f"{int(st[:2]) + 3:02d}{st[2:]}", "company time stamp (shown in Pacific time)", x["url"]
        elif rep == "MSFT" and d in notices:
            t, ev, src = "after close", "company notice: results 'after the close of the market' on this date", notices[d]
        else:
            ev, src = "NOT SHOWN: company page has a date but no time", x["url"]
        ok = t == "after close" or (bool(t) and t >= "16:00")
        rows.append({"reporter": rep, "report_date": d, "release_time_et": t, "evidence": ev, "evidence_url": src,
                     "timing_ok": ok or not t, "timing_shown": bool(t)})
    return pd.DataFrame(rows).sort_values(["report_date", "reporter"])


def clashes(dates) -> pd.DataFrame:
    """Releases between the close of T (16:00 ET) and the close of T+1, by kind a, b, c."""
    days = load_levels().index
    c = pd.read_csv(F / "clash_company_sites.csv")
    rel = [(t, pd.Timestamp(d), "company site") for t, d in zip(c["ticker"], c["datetime_et"])]
    s = sec_times()
    rel += [(t, a, h) for t, a, h in zip(s["ticker"], s["accepted"], s["href"]) if t not in ("MSFT", "GOOGL", "AMZN", "META")]
    for _, x in pd.read_csv(DATA / "samsung_dates.csv").iterrows():      # about 08:40 Seoul time = previous evening ET
        rel.append(("SAMSUNG", pd.Timestamp(x["date_kst"]) - pd.Timedelta(hours=4, minutes=20), x["evidence"]))
    kind = dict.fromkeys(["SKHYNIX", "SAMSUNG", "MU", "SNDK", "WDC"], "a") | dict.fromkeys(["NVDA", "AVGO", "MRVL", "AMD", "INTC"], "b")
    fomc = pd.read_csv(ROOT / "studies/11-2026-fed-path-vs-term-premium/data/raw/fomc_dates.csv")
    fomc = pd.to_datetime(fomc[(fomc["kind"] == "meeting") & (fomc["flag"] == "scheduled")]["date"])
    out = []
    for d in dates:
        t = pd.Timestamp(d)
        t1 = days[days.get_loc(t) + 1]
        lo, hi = t + pd.Timedelta(hours=16), t1 + pd.Timedelta(hours=16)
        seen = set()
        for n, w, src in rel:
            if lo <= w <= hi and n not in seen:
                seen.add(n)
                out.append({"event_date": d, "kind": kind[n], "name": n, "time_et": w.strftime("%Y-%m-%d %H:%M"), "source": src})
        if (fomc == t1).any():
            out.append({"event_date": d, "kind": "c", "name": "FOMC", "time_et": f"{t1.date()} 14:00", "source": "federalreserve.gov calendar (fed-path study)"})
    return pd.DataFrame(out, columns=["event_date", "kind", "name", "time_et", "source"])


def main():
    r = releases()
    r.to_csv(DATA / "releases.csv", index=False)
    print("G1 shown", int(r["timing_shown"].sum()), "of", len(r), "| not shown:", r[~r["timing_shown"]][["reporter", "report_date"]].values.tolist())
    print("   any shown time before 16:00:", r[r["timing_shown"] & ~r["timing_ok"]].values.tolist())
    L = pd.read_csv(DATA / "capex_guidance_ledger.csv")
    tm = r.set_index(["reporter", "report_date"])["release_time_et"]
    L["release_time_et"] = [tm[(a, b)] for a, b in zip(L["reporter"], L["report_date"])]
    L.to_csv(DATA / "capex_guidance_ledger.csv", index=False)
    print("G2", L.groupby(["reporter", "report_date"]).ngroups, "reporter-quarters;", L.assign(y=L["report_date"].str[:4]).groupby(["reporter", "y", "statement_type"]).size().unstack(fill_value=0).to_string())
    dates = sorted(r["report_date"].unique())
    c = clashes(dates)
    c.to_csv(DATA / "clashes.csv", index=False)
    print("G5\n", c.to_string())
    ev = build(L, r, c)
    ev.to_csv(DATA / "events.csv", index=False)
    S = regression_sample(ev)
    for v, n in ((1, "raise"), (0, "no change")):
        x = S[S["RAISE"] == v]
        print("G3", n, len(x), "dates over", x["season"].nunique(), "seasons")
    print("cuts", ev[ev["signal"] == -1]["event_date"].tolist(), "all-NA", ev[ev["signal"].isna()]["event_date"].tolist())
    print("G7\n", ev.assign(y=ev["event_date"].str[:4]).groupby(["y", "signal"]).size().unstack(fill_value=0))
    st = PriceStore(dates)
    miss = [d for d in dates if not (st.closes_exist(ALL, d) and st.closes_exist(ALL, st.shift(d, 1)))]
    print("G4 missing closes at T or T+1:", miss)
    lv = load_levels().pct_change(fill_method=None)
    non = lv[~st.guarded]
    big = {t: [(str(i.date()), round(v * 100, 1)) for i, v in non[t].items() if abs(v) > 0.4] for t in ALL}
    print("   non-event one-day moves above 40% (unadjusted split check):", {k: v for k, v in big.items() if v})
    ev.to_csv(DATA / "events.csv", index=False)
    print("clash dates a/b/c:", int(ev["clash_a"].sum()), int(ev["clash_b"].sum()), int(ev["clash_c"].sum()), "| in regression sample (a):", int(S["clash_a"].sum()))


if __name__ == "__main__":
    main()
