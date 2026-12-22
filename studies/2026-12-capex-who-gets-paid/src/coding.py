"""Mechanical capex-signal rules (PREREG section 3). Input is what a coder extracted from the
source documents; this module turns extracted numbers and words into codes."""
from __future__ import annotations

import math

import pandas as pd

REV_TOL, FIRST_TOL = 0.01, 0.10


def sign(x) -> int:
    return int(x > 0) - int(x < 0)


def code_row(r) -> float:
    """+1, 0, -1 or NaN for one reporter x report x target-year statement."""
    t = r["statement_type"]
    if t == "NA":
        return math.nan
    if t == "N":
        return 0
    if t == "Q":
        return {"higher": 1, "lower": -1, "same": 0, "unclear": 0}[r["direction"]]
    mid, prior = float(r["midpoint"]), float(r["prior_midpoint"])
    if t == "R":
        g = mid / prior - 1
        return sign(g) if abs(g) > REV_TOL + 1e-12 else 0
    if t == "F" and (pd.isna(prior) or pd.isna(r["base_prev"])):
        return math.nan  # an actual is missing: no code until it is sourced
    if t == "F":  # prior_midpoint = current-year actual or latest guide; base_prev = year before that
        new, old = mid - prior, prior - float(r["base_prev"])
        if old == 0:
            return sign(new)
        g = (new - old) / abs(old)
        return sign(g) if abs(g) > FIRST_TOL + 1e-12 else 0
    raise ValueError(t)


def reporter_codes(led: pd.DataFrame, col="code_final") -> pd.Series:
    """Sign of the sum of a reporter's codes in one report, ignoring NA; NaN if all are NA."""
    def f(s):
        s = s.dropna()
        return math.nan if s.empty else sign(s.sum())
    return led.groupby(["report_date", "reporter"])[col].apply(f)


def event_signals(led: pd.DataFrame, col="code_final") -> pd.Series:
    """Sign of the sum of reporter codes on one evening, ignoring NA; NaN if all are NA."""
    rc = reporter_codes(led, col)
    return rc.groupby(level=0).apply(lambda s: math.nan if s.dropna().empty else sign(s.dropna().sum()))


def cohen_kappa(a, b) -> tuple[float, float]:
    a, b = [str(x) for x in a], [str(x) for x in b]
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return po, (1.0 if pe == 1 else (po - pe) / (1 - pe))
