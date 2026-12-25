"""Post-hoc check, 25 Dec 2026: the C3 t-fit p-values with the missing (nu + 3) / (nu + 1) covariance factor put back.

Reads the committed 4-week panel only. Does not touch results.json or trials.csv.
Neither version is safe if the noise changes over time or the errors are serially correlated, so this corrects
the formula and does not turn C3 into a test: the effective sample is still about 5.8.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent


def t_fit(y, x, iters=500):
    """Same EM as run.py. Returns slope, its published standard error and nu."""
    X = np.column_stack([np.ones(len(y)), x])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    s2, nu = e.var(), 5.0

    def ll(v, e_, s2_):
        scale2 = s2_ * (v - 2) / v
        return np.sum(stats.t.logpdf(e_ / np.sqrt(scale2), v) - 0.5 * np.log(scale2))

    for _ in range(iters):
        w = (nu + 1) / (nu - 2 + e ** 2 / s2)
        b_new = np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (w * y))
        e = y - X @ b_new
        s2 = np.mean(w * e ** 2)
        nu_new = optimize.minimize_scalar(lambda v: -ll(v, e, s2), bounds=(2.05, 200), method="bounded").x
        done = np.max(np.abs(b_new - b)) < 1e-9 and abs(nu_new - nu) < 1e-6
        b, nu = b_new, nu_new
        if done:
            break
    w = (nu + 1) / (nu - 2 + e ** 2 / s2)
    cov = s2 * np.linalg.inv(X.T @ (X * w[:, None]))
    return b[1], np.sqrt(cov[1, 1]), nu


def main():
    d = pd.read_csv(HERE / "data/c3_share_vs_relative_price_4wk.csv", index_col=0)
    out = {}
    for name, f in (("levels", d), ("first_differences", d.diff().dropna())):
        b, se, nu = t_fit(f.share_pp.to_numpy(), f.ln_rel_price.to_numpy())
        k = np.sqrt((nu + 3) / (nu + 1))
        p = [float(2 * stats.t.sf(abs(b / s), len(f) - 2)) for s in (se, se * k)]
        out[name] = dict(n=len(f), slope=round(float(b), 2), nu=round(float(nu), 1), p_published=round(p[0], 3), p_corrected=round(p[1], 3))
    (HERE / "outputs/posthoc_tfit_covariance.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
