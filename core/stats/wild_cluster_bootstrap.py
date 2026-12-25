"""Wild cluster bootstraps with Webb (2014) six-point weights.

Two procedures live here, and only the second one imposes the null:

- ``wild_cluster_bootstrap``: unrestricted. It resamples around the ESTIMATED
  beta and is not studentised. Use it for descriptive standard errors only; its
  p-values reject too often when clusters are few or parameters are many.
- ``RestrictedWildClusterWald`` / ``wild_cluster_restricted_wald``: null-imposed
  and studentised (WCR). Use it for tests, joint or single-coefficient.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

# Webb (2014) six-point distribution
WEBB_WEIGHTS = np.array(
    [
        -np.sqrt(1.5),
        -1.0,
        -np.sqrt(0.5),
        np.sqrt(0.5),
        1.0,
        np.sqrt(1.5),
    ]
)


def ols(y: np.ndarray, X: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    """Return beta, residuals, R² (with intercept column already in X)."""
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    ss_res = float(np.sum(resid**2))
    ss_tot = float(np.sum((y - y.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    return beta, resid, r2


def adj_r2(r2: float, n: int, k: int) -> float:
    """k = number of regressors excluding intercept."""
    if n <= k + 1:
        return float("nan")
    return 1.0 - (1.0 - r2) * (n - 1) / (n - k - 1)


def design_matrix(df: pd.DataFrame, cols: list[str]) -> tuple[np.ndarray, np.ndarray, list[str]]:
    y = df["episode_return"].to_numpy(dtype=float)
    X_cols = [c for c in cols if c in df.columns]
    X = df[X_cols].to_numpy(dtype=float)
    X = np.column_stack([np.ones(len(df)), X])
    return y, X, ["intercept"] + X_cols


def wild_cluster_bootstrap(
    y: np.ndarray,
    X: np.ndarray,
    clusters: np.ndarray,
    n_boot: int = 999,
    seed: int = 42,
) -> dict:
    """Webb wild cluster bootstrap for coefficient SEs and percentile p-values.

    The null is NOT imposed: draws are generated around the estimated beta with
    unrestricted residuals, and the statistic is the raw coefficient, not a
    t-ratio. Percentile p-values built this way are anti-conservative with few
    clusters or few residual degrees of freedom. A large p is therefore still a
    non-rejection; a small p is not evidence on its own, so the key is named
    ``p_descriptive_not_a_test``. For a test, use ``wild_cluster_restricted_wald``.
    """
    rng = np.random.default_rng(seed)
    beta, resid, r2 = ols(y, X)
    uniq = pd.unique(clusters)
    g = len(uniq)
    boot = np.zeros((n_boot, X.shape[1]))
    cluster_index = {c: np.where(clusters == c)[0] for c in uniq}
    for b in range(n_boot):
        w = rng.choice(WEBB_WEIGHTS, size=g, replace=True)
        resid_star = resid.copy()
        for i, c in enumerate(uniq):
            resid_star[cluster_index[c]] = resid[cluster_index[c]] * w[i]
        y_star = X @ beta + resid_star
        beta_star, *_ = np.linalg.lstsq(X, y_star, rcond=None)
        boot[b] = beta_star
    se = boot.std(axis=0, ddof=1)
    # two-sided percentile p: twice the smaller share of draws on either side of 0
    # (no null imposed, not studentised; see the docstring)
    pvals = []
    for j in range(X.shape[1]):
        pj = 2 * min(float(np.mean(boot[:, j] <= 0)), float(np.mean(boot[:, j] >= 0)))
        pvals.append(min(pj, 1.0))
    return {
        "beta": beta,
        "se": se,
        "p_descriptive_not_a_test": np.array(pvals),
        "r2": r2,
        "n_boot": n_boot,
        "n_clusters": g,
    }


class RestrictedWildClusterWald:
    """Null-imposed, studentised wild cluster bootstrap for H0: beta[test_idx] = 0.

    For each draw the outcome is rebuilt from the RESTRICTED fit (tested columns
    dropped) with restricted residuals flipped by cluster-level Webb weights, and
    the Wald statistic is recomputed with that draw's own CR1 covariance.

    The design is factorised once, so many outcomes can be tested on one design
    (used to measure the false-positive rate).
    """

    def __init__(self, X: np.ndarray, clusters: np.ndarray, test_idx: list[int]):
        X = np.asarray(X, dtype=float)
        self.n, self.k = X.shape
        self.test_idx = [int(i) for i in test_idx]
        self.q = len(self.test_idx)
        if self.q == 0:
            raise ValueError("test_idx is empty")
        if np.linalg.matrix_rank(X) < self.k:
            raise ValueError("X is rank deficient")
        if self.n <= self.k:
            raise ValueError("no residual degrees of freedom")
        codes, uniq = pd.factorize(np.asarray(clusters))
        self.cluster_codes = codes
        self.n_clusters = len(uniq)
        if self.n_clusters <= self.q:
            raise ValueError("need more clusters than restrictions")
        x_pinv = np.linalg.pinv(X)
        x_r = np.delete(X, self.test_idx, axis=1)
        self.hat = X @ x_pinv
        self.hat_r = x_r @ np.linalg.pinv(x_r) if x_r.shape[1] else np.zeros((self.n, self.n))
        self.a = x_pinv[self.test_idx]  # beta[test_idx] = a @ y
        self.members = np.zeros((self.n_clusters, self.n))
        self.members[codes, np.arange(self.n)] = 1.0
        g = self.n_clusters
        self.scale = (g / (g - 1)) * ((self.n - 1) / (self.n - self.k))

    def wald(self, Y: np.ndarray) -> np.ndarray:
        """CR1 Wald statistic for each row of Y (m x n)."""
        Y = np.atleast_2d(np.asarray(Y, dtype=float))
        resid = Y - Y @ self.hat.T
        beta = Y @ self.a.T
        # cluster scores of the tested coefficients: m x G x q
        scores = np.stack([(resid * a_j) @ self.members.T for a_j in self.a], axis=-1)
        cov = self.scale * np.einsum("mgj,mgk->mjk", scores, scores)
        return np.einsum("mj,mj->m", beta, np.linalg.solve(cov, beta[..., None])[..., 0])

    def test(
        self, y: np.ndarray, n_boot: int = 9999, rng: np.random.Generator | None = None
    ) -> dict:
        """Observed Wald and bootstrap p = (1 + #{W* >= W}) / (n_boot + 1)."""
        rng = np.random.default_rng() if rng is None else rng
        y = np.asarray(y, dtype=float)
        w_obs = float(self.wald(y)[0])
        fit_r = self.hat_r @ y
        resid_r = y - fit_r
        n_ge, done, chunk = 0, 0, 2000
        while done < n_boot:
            m = min(chunk, n_boot - done)
            v = rng.choice(WEBB_WEIGHTS, size=(m, self.n_clusters))[:, self.cluster_codes]
            n_ge += int(np.sum(self.wald(fit_r + v * resid_r) >= w_obs))
            done += m
        return {
            "wald_cr1": w_obs,
            "df": self.q,
            "p": (1 + n_ge) / (n_boot + 1),
            "n_ge": n_ge,
            "n_boot": int(n_boot),
            "n_clusters": self.n_clusters,
        }


def wild_cluster_restricted_wald(
    y: np.ndarray,
    X: np.ndarray,
    clusters: np.ndarray,
    test_idx: list[int],
    n_boot: int = 9999,
    seed: int = 42,
) -> dict:
    """One-call form of ``RestrictedWildClusterWald`` with a fixed seed."""
    return RestrictedWildClusterWald(X, clusters, test_idx).test(
        y, n_boot=n_boot, rng=np.random.default_rng(seed)
    )


def episode_bootstrap_r2(
    y: np.ndarray,
    X: np.ndarray,
    n_boot: int = 999,
    seed: int = 7,
) -> dict:
    """Resample rows with replacement; distribution of adj-R² and betas."""
    rng = np.random.default_rng(seed)
    n, k = X.shape[0], X.shape[1] - 1
    beta, _resid, r2 = ols(y, X)
    boot_r2 = np.zeros(n_boot)
    boot_beta = np.zeros((n_boot, X.shape[1]))
    for b in range(n_boot):
        idx = rng.integers(0, n, size=n)
        bb, _, rr = ols(y[idx], X[idx])
        boot_beta[b] = bb
        boot_r2[b] = adj_r2(rr, n, k)
    return {
        "beta": beta,
        "r2": r2,
        "adj_r2": adj_r2(r2, n, k),
        "boot_adj_r2_mean": float(np.nanmean(boot_r2)),
        "boot_adj_r2_lo": float(np.nanpercentile(boot_r2, 2.5)),
        "boot_adj_r2_hi": float(np.nanpercentile(boot_r2, 97.5)),
        "boot_beta_se": boot_beta.std(axis=0, ddof=1),
    }
