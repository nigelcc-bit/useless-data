"""Data-only additions recorded in PREREG amendment A2 (no statistic computed here).

- ^NDX daily from 1985-10-01: needed for the S1 regression fit window 1987-2017.
- ^GSPC daily from 2017-06-01: underlying return r(t) for the S&P leveraged funds in H3.
Written to new files; the Step 0 raw files are not touched.
"""
import csv
import hashlib
import time
from datetime import datetime, timezone

import fetch_yahoo as fy

EXTRA = {"yahoo_ndx_daily_1985_now.csv": ("^NDX", datetime(1985, 10, 1, tzinfo=timezone.utc)),
         "yahoo_gspc_daily.csv": ("^GSPC", datetime(2017, 6, 1, tzinfo=timezone.utc))}


def main():
    with (fy.RAW / "MANIFEST.csv").open("a", newline="") as f:
        w = csv.writer(f)
        for name, (sym, start) in EXTRA.items():
            fy.P1 = int(start.timestamp())
            df, url = fy.pull(sym)
            df.to_csv(fy.RAW / name, index=False)
            sha = hashlib.sha256((fy.RAW / name).read_bytes()).hexdigest()
            w.writerow([name, url, datetime.now(timezone.utc).isoformat(timespec="seconds"), len(df),
                        df["date"].iloc[0], df["date"].iloc[-1], sha])
            print(name, len(df), df["date"].iloc[0], df["date"].iloc[-1])
            time.sleep(2)


if __name__ == "__main__":
    main()
