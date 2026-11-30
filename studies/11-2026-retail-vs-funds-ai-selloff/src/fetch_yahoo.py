"""Step 0 free pulls: NDX, QQQ, SMH, SOXX daily OHLCV from Yahoo (chart API), 2017-06-01 to now.

2017-06 start gives the 120-session look-back for 2018 episode highs. Raw files are written once to
data/raw/ and logged in data/raw/MANIFEST.csv (URL, pull time UTC, rows, first/last date, sha256).
Dollar volume (close x volume) is computed later, not here.
"""
from __future__ import annotations

import csv
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
UA = {"User-Agent": "Mozilla/5.0"}
SYMBOLS = {"yahoo_ndx_daily.csv": "^NDX", "yahoo_qqq_daily.csv": "QQQ",
           "yahoo_smh_daily.csv": "SMH", "yahoo_soxx_daily.csv": "SOXX"}
P1 = int(datetime(2017, 6, 1, tzinfo=timezone.utc).timestamp())


def pull(sym: str):
    url = (f"https://query2.finance.yahoo.com/v8/finance/chart/{requests.utils.quote(sym)}"
           f"?period1={P1}&period2={int(time.time()) + 86400}&interval=1d&events=history%7Csplit")
    for k in range(5):
        try:
            r = requests.get(url, headers=UA, timeout=60)
            if r.status_code == 200:
                break
        except requests.RequestException:
            pass
        time.sleep(2 ** (k + 1))
    j = r.json()["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    idx = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert(j["meta"]["exchangeTimezoneName"])
    df = pd.DataFrame({"date": idx.normalize().tz_localize(None).date, "open": q["open"], "high": q["high"],
                       "low": q["low"], "close": q["close"], "volume": q["volume"]})
    adj = j["indicators"].get("adjclose", [{}])[0].get("adjclose")
    if adj:
        df["adjclose"] = adj
    return df.dropna(subset=["close"]), url


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    man = RAW / "MANIFEST.csv"
    new = not man.exists()
    with man.open("a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["file", "source_url", "pulled_utc", "rows", "first", "last", "sha256"])
        for name, sym in SYMBOLS.items():
            df, url = pull(sym)
            df.to_csv(RAW / name, index=False)
            sha = hashlib.sha256((RAW / name).read_bytes()).hexdigest()
            w.writerow([name, url, datetime.now(timezone.utc).isoformat(timespec="seconds"), len(df),
                        df["date"].iloc[0], df["date"].iloc[-1], sha])
            print(name, len(df), df["date"].iloc[0], df["date"].iloc[-1])
            time.sleep(2)


if __name__ == "__main__":
    main()
