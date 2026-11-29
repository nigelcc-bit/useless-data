"""Fetch BTC market data (price, DVOL, funding) from public APIs.

Writes to ../data/:
  btc_price_daily.csv    yfinance BTC-USD (2014-09+) and CoinMetrics community PriceUSD (2010+)
  btc_dvol_daily.csv     Deribit DVOL (BTC) daily OHLC
  btc_funding_daily.csv  OKX BTC-USDT-SWAP daily mean of 8h funding (Binance and Bybit
                         geo-block this host); Deribit BTC-PERPETUAL daily mean of
                         hourly interest_8h as a longer-history second column.

Usage: python src/fetch_market.py [price|dvol|funding|all]
Raw API payloads are not saved. This script reruns end to end.
"""
from __future__ import annotations

import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import requests

DATA = Path(__file__).resolve().parents[1] / "data"
UA = {"User-Agent": "research-script"}
NOW_MS = int(time.time() * 1000)


def _get(url: str, params: dict, tries: int = 4) -> dict:
    for i in range(tries):
        r = requests.get(url, params=params, headers=UA, timeout=30)
        if r.status_code == 200:
            return r.json()
        time.sleep(2 ** i)
    r.raise_for_status()
    return {}


def price() -> pd.DataFrame:
    import yfinance as yf

    yfd = yf.download("BTC-USD", start="2014-01-01", interval="1d", auto_adjust=False,
                      progress=False)
    if isinstance(yfd.columns, pd.MultiIndex):
        yfd.columns = yfd.columns.get_level_values(0)
    yfd = yfd[["Close", "Volume"]].rename(columns={"Close": "yf_close", "Volume": "yf_volume_usd"})
    yfd.index = pd.to_datetime(yfd.index).tz_localize(None).normalize()

    rows, token = [], None
    while True:
        p = {"assets": "btc", "metrics": "PriceUSD", "frequency": "1d",
             "start_time": "2010-01-01", "page_size": 10000, "paging_from": "start"}
        if token:
            p["next_page_token"] = token
        j = _get("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics", p)
        rows += j.get("data", [])
        token = j.get("next_page_token")
        if not token:
            break
    cm = pd.DataFrame(rows)
    cm["date"] = pd.to_datetime(cm["time"]).dt.tz_localize(None).dt.normalize()
    cm = cm.set_index("date")[["PriceUSD"]].astype(float).rename(columns={"PriceUSD": "cm_price_usd"})

    df = cm.join(yfd, how="outer")
    df["close"] = df["yf_close"].fillna(df["cm_price_usd"])
    df["close_source"] = df["yf_close"].notna().map({True: "yfinance", False: "coinmetrics"})
    df.index.name = "date"
    df = df[df.index < pd.Timestamp(datetime.now(timezone.utc).date())]  # drop partial today
    df[["close", "close_source", "yf_close", "yf_volume_usd", "cm_price_usd"]].to_csv(
        DATA / "btc_price_daily.csv", float_format="%.6f")
    return df


def dvol() -> pd.DataFrame:
    rows, end = [], NOW_MS
    start = int(datetime(2021, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
    while True:
        j = _get("https://www.deribit.com/api/v2/public/get_volatility_index_data",
                 {"currency": "BTC", "start_timestamp": start, "end_timestamp": end,
                  "resolution": "1D"})["result"]
        rows += j["data"]
        cont = j.get("continuation")
        if not cont or not j["data"]:
            break
        end = cont
    df = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close"]).drop_duplicates("ts")
    df["date"] = pd.to_datetime(df["ts"], unit="ms").dt.normalize()
    df = df.sort_values("date").set_index("date")[["open", "high", "low", "close"]]
    df = df[df.index < pd.Timestamp(datetime.now(timezone.utc).date())]  # drop partial today
    df.to_csv(DATA / "btc_dvol_daily.csv")
    return df


def funding() -> pd.DataFrame:
    # OKX: pages of 100 going back via `after` (fundingTime older than).
    rows, after = [], None
    while True:
        p = {"instId": "BTC-USDT-SWAP", "limit": 100}
        if after:
            p["after"] = after
        d = _get("https://www.okx.com/api/v5/public/funding-rate-history", p).get("data", [])
        if not d:
            break
        rows += d
        after = d[-1]["fundingTime"]
        time.sleep(0.25)
    okx = pd.DataFrame(rows)
    okx["date"] = pd.to_datetime(okx["fundingTime"].astype("int64"), unit="ms").dt.normalize()
    okx["rate"] = okx["realizedRate"].replace("", None).fillna(okx["fundingRate"]).astype(float)
    okx_d = okx.groupby("date").agg(okx_funding_8h_mean=("rate", "mean"),
                                   okx_n=("rate", "size"))

    # Deribit: hourly records, request in 30-day windows.
    drows = []
    t0 = int(datetime(2019, 5, 1, tzinfo=timezone.utc).timestamp() * 1000)
    step = 30 * 86400 * 1000
    while t0 < NOW_MS:
        t1 = min(t0 + step, NOW_MS)
        drows += _get("https://www.deribit.com/api/v2/public/get_funding_rate_history",
                      {"instrument_name": "BTC-PERPETUAL", "start_timestamp": t0,
                       "end_timestamp": t1})["result"]
        t0 = t1
        time.sleep(0.1)
    der = pd.DataFrame(drows).drop_duplicates("timestamp")
    der["date"] = pd.to_datetime(der["timestamp"], unit="ms").dt.normalize()
    der_d = der.groupby("date").agg(deribit_interest_8h_mean=("interest_8h", "mean"),
                                    deribit_n=("interest_8h", "size"))

    df = der_d.join(okx_d, how="outer").sort_index()
    df = df[df.index < pd.Timestamp(datetime.now(timezone.utc).date())]
    df.index.name = "date"
    df.to_csv(DATA / "btc_funding_daily.csv", float_format="%.10f")
    return df


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name, fn in [("price", price), ("dvol", dvol), ("funding", funding)]:
        if what in (name, "all"):
            df = fn()
            print(name, len(df), df.index.min().date(), df.index.max().date())
