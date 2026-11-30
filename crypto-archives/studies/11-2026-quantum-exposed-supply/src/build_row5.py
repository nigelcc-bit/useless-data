"""Row 5 files from the 08/09 aggregates."""
from pathlib import Path
import pandas as pd

S = Path(__file__).resolve().parents[1]
d = pd.read_csv(S / "outputs/agg/dormant_full.csv", parse_dates=["day"])
d["btc_spent_over_10y"] = d.sat_spent.astype(float) / 1e8
idx = pd.date_range("2019-01-03", "2026-11-28", freq="D")
d = d.set_index("day").reindex(idx)
d["n_inputs"] = d.n_inputs.fillna(0).astype(int)
d["btc_spent_over_10y"] = d.btc_spent_over_10y.fillna(0.0)
d.index.name = "date"
d[["btc_spent_over_10y", "n_inputs"]].to_csv(S / "data/dormant_spends_daily.csv", float_format="%.8f")

p = pd.read_csv(S / "outputs/agg/p2pk_spends_full.csv", parse_dates=["block_timestamp"])
p["date"] = p.block_timestamp.dt.date
p["btc"] = p.sat_spent.astype(float) / 1e8
p = p.sort_values("block_timestamp")[["date", "block_timestamp", "block_number", "btc", "n_inputs"]]
p.to_csv(S / "data/p2pk_spends.csv", index=False, float_format="%.8f")
print("dormant total", d.btc_spent_over_10y.sum(), "days>0", (d.btc_spent_over_10y > 0).sum())
print(d.loc["2025-07-01":"2025-07-31"].query("btc_spent_over_10y > 1000"))
print(d.btc_spent_over_10y.nlargest(5))
print("p2pk rows", len(p), "by year:", p.groupby(pd.to_datetime(p.date).dt.year).btc.sum().round(0).to_dict())
