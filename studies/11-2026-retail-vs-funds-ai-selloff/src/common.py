"""Shared paths, loaders and the trial ledger for Study 6. Pre-registration: PREREG.md (0304cf9, amendments A1-A2)."""
from __future__ import annotations

import datetime as dt
from pathlib import Path

import numpy as np
import pandas as pd

STUDY = Path(__file__).resolve().parents[1]
RAW = STUDY / "data" / "raw"
OUT = STUDY / "outputs"
OUT.mkdir(exist_ok=True)
SEED = 7

R1_FUNDS = ["TQQQ", "QLD", "UPRO", "SSO"]
R2_FUNDS = ["SQQQ", "QID", "SPXU", "SDS"]
LEV = {"TQQQ": 3, "QLD": 2, "QID": -2, "SQQQ": -3, "UPRO": 3, "SSO": 2, "SDS": -2, "SPXU": -3,
       "SOXL": 3, "SOXS": -3}
NASDAQ_FUNDS = ["TQQQ", "QLD", "QID", "SQQQ"]
SP_FUNDS = ["UPRO", "SSO", "SDS", "SPXU"]
SEMI_FUNDS = ["SOXL", "SOXS"]
H2_START, H2_END = pd.Timestamp("2018-01-05"), pd.Timestamp("2026-09-25")
AAII_FIT_END = pd.Timestamp("2017-12-31")


def yahoo(name: str) -> pd.DataFrame:
    return pd.read_csv(RAW / name, parse_dates=["date"]).set_index("date").sort_index()


def ndx_close(long: bool = False) -> pd.Series:
    return yahoo("yahoo_ndx_daily_1985_now.csv" if long else "yahoo_ndx_daily.csv")["close"]


def proshares() -> pd.DataFrame:
    return pd.read_csv(RAW / "4_leveraged_etf_shares" / "proshares_geared_daily_shares_flows_2018_now.csv",
                       parse_dates=["date"])


def proshares_wide(col: str) -> pd.DataFrame:
    return proshares().pivot(index="date", columns="ticker", values=col).sort_index()


def soxl_soxs_shares() -> pd.DataFrame:
    r = pd.read_csv(RAW / "4_leveraged_etf_shares" / "reconstructed_shares_outstanding_from_flows_2025_now.csv",
                    parse_dates=["date"]).set_index("date")
    return pd.DataFrame({"SOXL": r["SOXL_shares_out_reconstructed"], "SOXS": r["SOXS_shares_out_reconstructed"]})


def pack_yahoo() -> pd.DataFrame:
    return pd.read_csv(RAW / "4_leveraged_etf_shares" / "yahoo_daily_close_split_adjusted.csv",
                       parse_dates=["date"]).set_index("date").sort_index()


def on_or_before(s: pd.Series, d) -> float:
    s = s.dropna()
    s = s[s.index <= pd.Timestamp(d)]
    return float(s.iloc[-1]) if len(s) else np.nan


def cftc_net() -> pd.DataFrame:
    c = pd.read_csv(RAW / "cftc_tff_futures_es_nq_2014_now.csv")
    c["date"] = pd.to_datetime(c["report_date_as_yyyy_mm_dd"].str[:10])
    c["net"] = c["lev_money_positions_long"] - c["lev_money_positions_short"]
    w = c.pivot_table(index="date", columns="cftc_contract_market_code", values="net", aggfunc="sum")
    w = w.rename(columns={"13874A": "ES", "209742": "NQ", "13874U": "MES", "209747": "MNQ"})
    w["F"] = w["ES"] + w["NQ"]
    return w.sort_index()


def aaii() -> pd.DataFrame:
    a = pd.read_csv(RAW / "5_aaii" / "aaii_sentiment_weekly_1987_now.csv", parse_dates=["date"])
    a["survey_wed"] = a["date"] - pd.to_timedelta((a["date"].dt.weekday - 2) % 7, unit="D")
    return a.sort_values("date").reset_index(drop=True)


def bh(p):
    p = np.asarray(p, float)
    adj = np.full_like(p, np.nan)
    ok = ~np.isnan(p)
    pv = p[ok]
    m = len(pv)
    if m:
        o = np.argsort(pv)
        r = pv[o] * m / np.arange(1, m + 1)
        r = np.minimum.accumulate(r[::-1])[::-1]
        a = np.empty(m)
        a[o] = np.minimum(r, 1)
        adj[ok] = a
    return adj


class Ledger:
    """Every test and variant is a row in outputs/trials.csv. family='BH' rows enter the BH step."""

    def __init__(self):
        self.rows: list[dict] = []

    def add(self, hypothesis, test, variant, statistic, n, result, raw_p=None, family=""):
        self.rows.append(dict(trial_id=len(self.rows) + 1, hypothesis=hypothesis, test=test, variant=variant,
                              statistic=statistic, n=n, raw_p=raw_p, family=family, result=result,
                              timestamp=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")))

    def frame(self) -> pd.DataFrame:
        df = pd.DataFrame(self.rows)
        df["bh_p"] = np.nan
        m = df["family"] == "BH"
        df.loc[m, "bh_p"] = bh(df.loc[m, "raw_p"].astype(float).to_numpy())
        return df

    def save(self):
        df = self.frame()
        df.to_csv(OUT / "trials.csv", index=False)
        return df
