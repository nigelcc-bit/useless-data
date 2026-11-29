"""Turn 06b flows (created/spent by flow month, type, address first-spend month) into
month-end unspent stocks by exposure class x type."""
from __future__ import annotations

import pandas as pd

STRUCTURAL = {"pubkey", "multisig", "witness_v1_taproot"}


def stocks(flows: pd.DataFrame, last_month_end: str) -> pd.DataFrame:
    fl = flows.copy()
    fl["flow_m"] = pd.to_datetime(fl.flow_m) + pd.offsets.MonthEnd(0)
    fl["f_m"] = pd.to_datetime(fl.f_m) + pd.offsets.MonthEnd(0)
    fl["sgn"] = fl.side.map({"created": 1, "spent": -1}) * fl.sat.astype(float) / 1e8
    out = []
    for m in pd.date_range("2009-01-31", last_month_end, freq="ME"):
        x = fl[fl.flow_m <= m]
        cls = pd.Series("not_exposed", index=x.index)
        cls[x.f_m.notna() & (x.f_m <= m)] = "operational"
        cls[x.type.isin(STRUCTURAL)] = "structural"
        g = x.groupby([cls, x.type]).sgn.sum()
        g.index.names = ["exposure_class", "type"]
        out.append(g.rename("btc_unspent").reset_index().assign(month_end=m))
    return pd.concat(out)[["month_end", "exposure_class", "type", "btc_unspent"]]
