"""Builds data/events.csv (one row per event evening) from the ledger and the clash table."""
from __future__ import annotations

import pandas as pd

from .coding import event_signals
from .config import DATA


def season_of(d: pd.Timestamp) -> str:
    """Earnings season = calendar quarter in which the report was released."""
    return f"{d.year}Q{d.quarter}"


def build(ledger: pd.DataFrame, releases: pd.DataFrame, clashes: pd.DataFrame) -> pd.DataFrame:
    led = ledger.copy()
    rel = releases[releases["timing_ok"].astype(bool)]
    sig = event_signals(led)
    noq = led.copy()
    noq.loc[noq["statement_type"] == "Q", "code_final"] = 0
    sig_noq = event_signals(noq)
    has_f = led.groupby("report_date")["statement_type"].apply(lambda s: bool((s == "F").any()))
    rows = []
    for d, g in rel.groupby("report_date"):
        t = pd.Timestamp(d)
        c = clashes[clashes["event_date"] == d]["kind"].tolist() if len(clashes) else []
        rows.append({"event_date": d, "season": season_of(t), "reporters": "+".join(sorted(g["reporter"])),
                     "signal": sig.get(d), "signal_noQ": sig_noq.get(d), "has_F": bool(has_f.get(d, False)),
                     "clash_a": "a" in c, "clash_b": "b" in c, "clash_c": "c" in c})
    return pd.DataFrame(rows).sort_values("event_date").reset_index(drop=True)


def load_events() -> pd.DataFrame:
    return pd.read_csv(DATA / "events.csv", parse_dates=["event_date"])


def regression_sample(ev: pd.DataFrame, col="signal") -> pd.DataFrame:
    """Raise (+1) and no-change (0) dates. Cuts and all-NA dates are left out."""
    s = ev[ev[col].isin([0, 1])].copy()
    s["RAISE"] = s[col].astype(int)
    return s.reset_index(drop=True)
