"""One confirmatory test plus its four stability checks. Used by the analysis and by the
verdict-reachability simulation, so both run the same code."""
from __future__ import annotations

import numpy as np

from .config import MIN_GROUP, P_STABLE
from .inference import WCR


def enough(d) -> bool:
    d = np.asarray(d)
    return int((d == 1).sum()) >= MIN_GROUP and int((d == 0).sum()) >= MIN_GROUP


def one_test(y, d, season, w=None, X0=None, interval=True, engine=None) -> dict:
    y, d, season = np.asarray(y, float), np.asarray(d), np.asarray(season)
    out = {"n": len(y), "n_raise": int((d == 1).sum()), "n_nochange": int((d == 0).sum()),
           "seasons": len(np.unique(season)), "b": np.nan, "se": np.nan, "p": np.nan, "lo": np.nan, "hi": np.nan,
           "max_weight": float(np.max(w) / np.sum(w)) if w is not None else 1 / len(y)}
    if not enough(d):
        return out | {"note": f"a group has fewer than {MIN_GROUP} dates: events listed, no p-value"}
    m = engine or WCR(d, season, w, X0)
    out["b"], out["se"] = m.estimate(y)
    out["p"] = m.p_value(y)
    if interval:
        out["lo"], out["hi"] = m.interval(y)
    return out | {"note": ""}


def year_dummies(year) -> np.ndarray:
    year = np.asarray(year)
    return (year[:, None] == np.unique(year)[None, :]).astype(float)


def stability(y, d, season, w, clash_a, year, detail=False):
    """(1) sign holds leaving out each season; (2) p <= 0.10 without the most influential date;
    (3) sign holds without G5(a) clash dates; (4) with calendar-year fixed effects the sign holds
    and the restricted-bootstrap raw p <= 0.10 (PREREG Revision 1)."""
    y, d, season, w, year = map(np.asarray, (y, d, season, w, year))
    clash_a = np.asarray(clash_a, bool)
    m = WCR(d, season, w, b=1)
    b = m.estimate(y)[0]

    def est(keep):
        if len(np.unique(d[keep])) < 2:
            return np.nan
        return WCR(d[keep], season[keep], w[keep], b=1).estimate(y[keep])[0]
    loso = {s: est(season != s) for s in np.unique(season)}
    c1 = all(np.isfinite(v) and np.sign(v) == np.sign(b) for v in loso.values())
    i = int(np.argmax(np.abs(m.influence(y))))
    keep = np.arange(len(y)) != i
    p2 = WCR(d[keep], season[keep], w[keep]).p_value(y[keep])
    b3 = est(~clash_a)
    c3 = bool(np.isfinite(b3) and np.sign(b3) == np.sign(b))
    fe = WCR(d, season, w, X0=year_dummies(year))
    b4, p4 = fe.estimate(y)[0], fe.p_value(y)
    checks = (bool(c1), bool(p2 <= P_STABLE), c3, bool(np.sign(b4) == np.sign(b) and p4 <= P_STABLE))
    if detail:
        return checks, {"loso": loso, "influential_index": i, "p_without_influential": p2, "b_without_clash_a": b3,
                        "b_year_fe": b4, "p_year_fe": p4}
    return checks
