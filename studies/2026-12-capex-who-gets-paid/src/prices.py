"""Price loader with the event-return guard.

Any return dated T to T+5 of a sample event raises EventReturnGuard unless PREREG.md is
hash-locked (and unchanged) AND the caller passed --stage2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (AI_BASKET, CONTROLS, DATA, GAP, GUARD_AFTER, MIN_DAYS, OUTCOMES, ROOT, STUDY, WINDOW)


class EventReturnGuard(RuntimeError):
    pass


def prereg_locked(study=STUDY) -> bool:
    spec = study / "PREREG.md"
    if not (study / "PREREG.md.lock").exists() or not spec.exists():
        return False
    from cipherlab import prereg as cl
    return bool(cl.check(spec)[0])


def load_levels() -> pd.DataFrame:
    """Adjusted closes: repo panel plus the two control names (data/controls_adj_close.csv)."""
    a = pd.read_parquet(ROOT / "data" / "processed" / "adj_close.parquet")
    c = pd.read_csv(DATA / "controls_adj_close.csv", index_col=0, parse_dates=True)
    cols = sorted({t for s in OUTCOMES.values() for leg in s for t in leg} | set(AI_BASKET) | {"SPY"})
    return a[cols].join(c[list(CONTROLS)], how="left")


class PriceStore:
    """All access to returns goes through here. `events` = every release date in the sample."""

    def __init__(self, events, levels: pd.DataFrame | None = None, stage2: bool = False, locked=prereg_locked):
        self._lv = load_levels() if levels is None else levels
        self.days = self._lv.index
        self.events = pd.DatetimeIndex(sorted(set(pd.to_datetime(list(events)))))
        missing = [d for d in self.events if d not in self.days]
        if missing:
            raise ValueError(f"event dates that are not trading days: {missing}")
        self._pos = {d: i for i, d in enumerate(self.days)}
        self.guarded = np.zeros(len(self.days), bool)
        for d in self.events:
            i = self._pos[d]
            self.guarded[i:i + GUARD_AFTER + 1] = True
        self.unlocked = bool(stage2 and locked())
        self._ret = self._lv.pct_change(fill_method=None) * 100.0

    def shift(self, day, k: int) -> pd.Timestamp:
        return self.days[self._pos[pd.Timestamp(day)] + k]

    def returns(self, days) -> pd.DataFrame:
        """Close-to-close % returns on the given days. Guarded."""
        days = pd.DatetimeIndex(days)
        idx = np.array([self._pos[d] for d in days], dtype=int)
        if self.guarded[idx].any() and not self.unlocked:
            bad = [str(self.days[i].date()) for i in idx if self.guarded[i]][:3]
            raise EventReturnGuard(f"event-window returns are locked in Stage 1 (e.g. {bad})")
        return self._ret.iloc[idx]

    def closes_exist(self, tickers, day) -> bool:
        """Existence only; never returns or prints a level."""
        return bool(self._lv.loc[pd.Timestamp(day), list(tickers)].notna().all())

    def window(self, day, exclude=None) -> np.ndarray:
        """Positions of the estimation window for `day` (the event date T).

        The 120 most recent trading days ending at or before T-6 that are not themselves dated
        T'..T'+5 of a sample event. Excluded days are the same in both stages, so Stage 1 weights
        equal Stage 2 weights and no event-window return enters a normal-return model.
        """
        ex = self.guarded if exclude is None else exclude
        end = self._pos[pd.Timestamp(day)] - GAP
        ok = np.flatnonzero(~ex[1:end + 1]) + 1
        return ok[-WINDOW:]


def spread(ret: pd.DataFrame, legs) -> np.ndarray:
    long, short = legs
    return (ret[list(long)].mean(axis=1, skipna=False) - ret[list(short)].mean(axis=1, skipna=False)).to_numpy()


def design(ret: pd.DataFrame) -> np.ndarray:
    return np.column_stack([np.ones(len(ret)), ret["SPY"], ret[list(CONTROLS)].mean(axis=1, skipna=False)])


def fit_window(store: PriceStore, day, legs, exclude=None) -> dict:
    """Normal-return model for one outcome spread. Regressing the spread on the common factors
    equals taking each leg's abnormal return and differencing them."""
    r = store._ret.iloc[store.window(day, exclude)]
    y, X = spread(r, legs), design(r)
    ok = np.isfinite(y) & np.isfinite(X).all(axis=1)
    if ok.sum() < MIN_DAYS:
        return {"coef": None, "var": np.nan, "n": int(ok.sum())}
    coef, *_ = np.linalg.lstsq(X[ok], y[ok], rcond=None)
    e = y[ok] - X[ok] @ coef
    return {"coef": coef, "var": float(e @ e / (ok.sum() - 3)), "n": int(ok.sum())}


def abnormal(store: PriceStore, day_t, k: int, legs, fit=None) -> float:
    """Abnormal spread on trading day T+k, using the model estimated for T. Guarded."""
    fit = fit or fit_window(store, day_t, legs)
    r = store.returns([store.shift(day_t, k)])
    return float(spread(r, legs)[0] - (design(r) @ fit["coef"])[0])
