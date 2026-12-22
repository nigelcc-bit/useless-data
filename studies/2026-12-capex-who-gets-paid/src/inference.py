"""Weighted least squares with a restricted wild cluster bootstrap-t (Webb weights).

The null b = b0 is imposed: residuals come from the regression WITHOUT the tested regressor,
cluster weights multiply those restricted residuals, and the cluster-robust t is recomputed in
every draw. (core/stats/wild_cluster_bootstrap.py does not impose the null and is not used.)
"""
from __future__ import annotations

import numpy as np

from .config import B, SEED

WEBB = np.array([-np.sqrt(1.5), -1.0, -np.sqrt(0.5), np.sqrt(0.5), 1.0, np.sqrt(1.5)])


def webb_draws(g: int, b: int = B, seed: int = SEED) -> np.ndarray:
    return np.random.default_rng(seed).choice(WEBB, size=(b, g))


class WCR:
    """Precomputes everything that does not depend on y."""

    def __init__(self, d, clusters, w=None, X0=None, V=None, b=B, seed=SEED):
        d = np.asarray(d, float)
        n = len(d)
        sw = np.sqrt(np.ones(n) if w is None else np.asarray(w, float) / np.mean(w))
        X0 = np.ones((n, 1)) if X0 is None else np.asarray(X0, float)
        self.sw, self.X0 = sw, X0 * sw[:, None]
        self.d = d * sw
        self.pinv0 = np.linalg.pinv(self.X0)
        self.dt = self.d - self.X0 @ (self.pinv0 @ self.d)      # D with X0 partialled out
        self.S = float(self.dt @ self.dt)
        if self.S < 1e-10:
            raise ValueError("no variation in the regressor after partialling out")
        self.cl, self.g = np.unique(np.asarray(clusters), return_inverse=True)
        self.G, self.n, self.k = len(self.cl), n, np.linalg.matrix_rank(self.X0) + 1
        self.M = np.zeros((self.G, n))
        self.M[self.g, np.arange(n)] = 1.0
        self.adj = self.G / (self.G - 1) * (n - 1) / (n - self.k)
        self.C = self.M @ (self.dt ** 2)                        # G
        self.A = self.M @ (self.dt[:, None] * self.X0)          # G x k0
        self.V = webb_draws(self.G, b, seed) if V is None else V

    def estimate(self, y) -> tuple[float, float]:
        yt = np.asarray(y, float) * self.sw
        b = float(self.dt @ yt / self.S)
        e = yt - self.X0 @ (self.pinv0 @ yt) - self.dt * b
        s = self.M @ (self.dt * e)
        return b, float(np.sqrt(self.adj * (s @ s)) / self.S)

    def p_value(self, y, b0: float = 0.0) -> float:
        yt = np.asarray(y, float) * self.sw - b0 * self.d
        u = yt - self.X0 @ (self.pinv0 @ yt)                    # restricted residuals
        b, se = self.estimate(np.asarray(y, float) - b0 * self.d / self.sw)
        t = abs(b / se)
        sg = self.M @ (self.dt * u)                             # G
        # coefficients of X0 in each bootstrap sample: pinv0 (u*v)
        Q = (self.pinv0 * u) @ self.M.T                         # k0 x G
        bs = self.V @ sg / self.S
        score = self.V * sg - (self.V @ Q.T) @ self.A.T - bs[:, None] * self.C
        ses = np.sqrt(self.adj * np.einsum("ij,ij->i", score, score)) / self.S
        with np.errstate(divide="ignore", invalid="ignore"):
            ts = np.abs(bs / ses)
        ts = np.where(np.isfinite(ts), ts, np.inf)
        return float((1 + np.sum(ts >= t - 1e-12)) / (len(self.V) + 1))

    def interval(self, y, level=0.95, span=60.0, tol=1e-3) -> tuple[float, float]:
        """Invert the test: outermost b0 not rejected, searched outward from the estimate."""
        b, se = self.estimate(y)
        alpha = 1 - level

        def edge(sgn):
            step = max(se, 1e-6)
            inside, x = b, b + sgn * step
            while self.p_value(y, x) > alpha:
                inside, x = x, x + sgn * step
                if abs(x - b) > span:
                    return sgn * np.inf
            lo, hi = inside, x
            while abs(hi - lo) > tol:
                m = (lo + hi) / 2
                lo, hi = (m, hi) if self.p_value(y, m) > alpha else (lo, m)
            return (lo + hi) / 2
        return edge(-1), edge(1)

    def influence(self, y) -> np.ndarray:
        """Exact change in b when each date is dropped (b_full - b_without_i)."""
        yt = np.asarray(y, float) * self.sw
        b = self.dt @ yt / self.S
        X = np.column_stack([self.X0, self.d])
        H = np.einsum("ij,ji->i", X, np.linalg.pinv(X))
        e = yt - self.X0 @ (self.pinv0 @ yt) - self.dt * b
        return self.dt * e / (self.S * np.clip(1 - H, 1e-9, None))
