"""Rerun every BigQuery step of Study 1 through the guarded runner (dry run + caps + ledger).

Usage (from the study folder):
  python src/run_queries.py test       # 2009-2012 tests -> outputs/test/
  python src/run_queries.py full       # rows 1, 2, 4, 5 full history -> outputs/agg/
  python src/run_queries.py row3       # 06b no-age exposure flows (594.7 GB: needs owner approval
                                       # to lift the 300 GB per-query cap; see validation.md)
Then: python src/build.py && python src/build_row5.py
Cloud session without ADC: prefix with BQ_PROXY_TOKEN=1.
"""
import sys
from datetime import datetime, timezone as tz
from pathlib import Path

from bq import run, GB

S = Path(__file__).resolve().parents[1]
T0 = datetime(2009, 1, 1, tzinfo=tz.utc)
T13 = datetime(2013, 1, 1, tzinfo=tz.utc)
NOW = datetime(2026, 12, 1, tzinfo=tz.utc)       # rows 2: through latest block
SPEND_END = datetime(2026, 11, 29, tzinfo=tz.utc)  # row 5: complete days only
ROW3_END = datetime(2026, 11, 1, tzinfo=tz.utc)    # latest complete month-end 2026-10-31
TEN_Y = 315576000                                   # 3652.5 days in seconds


def save(df, sub, name):
    (S / "outputs" / sub).mkdir(parents=True, exist_ok=True)
    df.to_csv(S / "outputs" / sub / name, index=False)


def test():
    P = {"start_ts": T0, "end_ts": T13}
    save(run("03_created_by_type_monthly.sql", "TEST 2009-2012: created by type", P, cap=10 * GB), "test", "created_2009_2012.csv")
    save(run("04_spent_by_type_monthly.sql", "TEST 2009-2012: spent by type", P, cap=10 * GB), "test", "spent_2009_2012.csv")
    save(run("06_exposure_monthly.sql", "TEST 2009-2012: exposure x age", {"end_ts": T13}, cap=30 * GB), "test", "exposure_2009_2012.csv")
    save(run("06b_exposure_noage_flows.sql", "TEST 2009-2012: exposure no-age flows", {"end_ts": T13}, cap=5 * GB), "test", "exposure_noage_flows_2009_2012.csv")
    save(run("07_special_coinbases.sql", "unspendable coinbases", cap=5 * GB), "test", "special_coinbases.csv")


def full():
    save(run("01_freshness_blocks.sql", "freshness: blocks", cap=1 * GB), "agg", "fresh_blocks.csv")
    save(run("02_freshness_transactions.sql", "freshness: transactions", cap=15 * GB), "agg", "fresh_tx.csv")
    save(run("05_issued_blocks_monthly.sql", "issued supply: blocks per month", cap=1 * GB), "agg", "blocks_monthly.csv")
    P = {"start_ts": T0, "end_ts": NOW}
    save(run("03_created_by_type_monthly.sql", "FULL: created by type", P, cap=170 * GB), "agg", "created_full.csv")
    save(run("04_spent_by_type_monthly.sql", "FULL: spent by type", P, cap=155 * GB), "agg", "spent_full.csv")
    save(run("08_p2pk_spends_after_2012.sql", "FULL: P2PK spends", {"end_ts": SPEND_END}, cap=100 * GB), "agg", "p2pk_spends_full.csv")
    save(run("09_dormant_spends_daily.sql", "FULL: >=10y spends daily",
             {"start_ts": datetime(2019, 1, 3, tzinfo=tz.utc), "end_ts": SPEND_END, "min_age_s": TEN_Y},
             cap=260 * GB), "agg", "dormant_full.csv")


def row3():
    # Raises CapExceeded under the default 300 GB cap; pass a higher cap only with owner approval.
    save(run("06b_exposure_noage_flows.sql", "FULL: exposure no-age flows", {"end_ts": ROW3_END}),
         "agg", "exposure_noage_flows_full.csv")


if __name__ == "__main__":
    {"test": test, "full": full, "row3": row3}[sys.argv[1]]()
