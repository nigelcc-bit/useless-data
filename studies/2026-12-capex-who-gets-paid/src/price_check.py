"""G4: TXN and ADI closes against Nasdaq on the 20 random non-event days of data/price_check_days.csv.

    python -m src.price_check
Reads only those 20 dates from the Nasdaq file. Prints no other date.
"""
import json

import pandas as pd

from .config import DATA


def main():
    f = DATA / "price_check_days.csv"
    t = pd.read_csv(f, index_col=0, parse_dates=True)
    for tk in ("TXN", "ADI"):
        raw = json.loads(json.loads((DATA / "raw" / "prices" / f"nasdaq_{tk}.json").read_text())["rawHtml"])["data"]
        assert raw["symbol"] == tk
        want = set(t.index)
        c = {d: float(r["close"].replace("$", "").replace(",", "")) for r in raw["tradesTable"]["rows"]
             if (d := pd.to_datetime(r["date"], format="%m/%d/%Y")) in want}
        t[f"{tk}_second_source"] = pd.Series(c)
        t[f"{tk}_diff_pct"] = ((t[f"{tk}_second_source"] / t[f"{tk}_yahoo_close"] - 1) * 100).round(4)
        print(tk, "days matched", len(c), "largest difference %", t[f"{tk}_diff_pct"].abs().max())
    t.to_csv(f)


if __name__ == "__main__":
    main()
