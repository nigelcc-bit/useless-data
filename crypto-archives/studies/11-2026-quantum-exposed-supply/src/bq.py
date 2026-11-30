"""Guarded BigQuery runner for Study 1.

Every query: dry run -> ledger row -> cap checks -> real run with maximum_bytes_billed
-> ledger row with bytes billed. Caps: 300 GB per query, 800 GB per calendar month
(summed over this study's ledger). Only aggregated results come back.

Auth: application-default credentials when present. In a cloud session without ADC,
set BQ_PROXY_TOKEN=1 and the network proxy injects the real bearer token.
"""
from __future__ import annotations

import csv
import os
from datetime import datetime, timezone
from pathlib import Path

from google.cloud import bigquery

PROJECT = "rapid-spider-516206-e3"
STUDY = Path(__file__).resolve().parents[1]
LEDGER = STUDY / "outputs" / "bq_ledger.csv"
SQL_DIR = STUDY / "sql"
GB = 10**9
PER_QUERY_CAP = 300 * GB
MONTH_CAP = 800 * GB
FIELDS = ["timestamp_utc", "purpose", "sql_file", "kind", "bytes_estimated", "bytes_billed",
          "job_id", "note"]


class CapExceeded(RuntimeError):
    pass


def client() -> bigquery.Client:
    if os.environ.get("BQ_PROXY_TOKEN"):
        from google.oauth2.credentials import Credentials
        return bigquery.Client(project=PROJECT, credentials=Credentials(token="proxy-injected"))
    return bigquery.Client(project=PROJECT)


def _log(**row) -> None:
    new = not LEDGER.exists()
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        w.writerow({"timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    **row})


def billed_this_month() -> int:
    if not LEDGER.exists():
        return 0
    ym = datetime.now(timezone.utc).strftime("%Y-%m")
    with LEDGER.open() as f:
        return sum(int(r["bytes_billed"] or 0) for r in csv.DictReader(f)
                   if r["kind"] == "run" and r["timestamp_utc"].startswith(ym))


def _params(params: dict | None):
    out = []
    for k, v in (params or {}).items():
        t = "INT64" if isinstance(v, int) else "TIMESTAMP" if "ts" in k else \
            "DATE" if "date" in k else "STRING"
        out.append(bigquery.ScalarQueryParameter(k, t, v))
    return out


def dry_run(sql: str, purpose: str, sql_file: str = "", params: dict | None = None) -> int:
    cfg = bigquery.QueryJobConfig(dry_run=True, use_query_cache=False,
                                  query_parameters=_params(params))
    job = client().query(sql, job_config=cfg)
    est = int(job.total_bytes_processed or 0)
    _log(purpose=purpose, sql_file=sql_file, kind="dry_run", bytes_estimated=est,
         bytes_billed=0, job_id="", note="")
    return est


def run(sql_file: str, purpose: str, params: dict | None = None, cap: int = PER_QUERY_CAP,
        execute: bool = True):
    """Dry-run then (if within caps) run. Returns a DataFrame, or None if execute=False."""
    sql = (SQL_DIR / sql_file).read_text()
    est = dry_run(sql, purpose, sql_file, params)
    used = billed_this_month()
    print(f"[dry] {sql_file}: est {est / GB:.2f} GB; month so far {used / GB:.2f} GB")
    if est > cap:
        raise CapExceeded(f"{sql_file}: estimate {est / GB:.1f} GB > per-query cap {cap / GB:.0f} GB")
    if used + est > MONTH_CAP:
        raise CapExceeded(f"{sql_file}: would bring month to {(used + est) / GB:.1f} GB > 800 GB")
    if not execute:
        return None
    cfg = bigquery.QueryJobConfig(maximum_bytes_billed=cap, use_query_cache=True,
                                  query_parameters=_params(params))
    job = client().query(sql, job_config=cfg)
    rows = job.result()
    billed = int(job.total_bytes_billed or 0)
    _log(purpose=purpose, sql_file=sql_file, kind="run", bytes_estimated=est,
         bytes_billed=billed, job_id=job.job_id, note=f"rows={rows.total_rows}")
    df = rows.to_dataframe(create_bqstorage_client=False)
    print(f"[run] {sql_file}: billed {billed / GB:.2f} GB, {len(df)} rows")
    return df
