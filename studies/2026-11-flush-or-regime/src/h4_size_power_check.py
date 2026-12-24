"""How often does each H4 test reject when nothing rotated, and when something did?

Reproduces the research desk's check of the v1 H4 inference (24 Dec 2026) with
the library test in ``core.stats.wild_cluster_bootstrap``. Simulated outcomes use
the real 72 x 24 design. "No rotation" outcomes are the fit with all 11
slope x E7 terms removed plus noise; "rotation" outcomes are the full fit plus noise.

Writes ``outputs/exhibits/h4_size_power.json``. Diagnostic only: nothing here is a
hypothesis test and nothing enters the FDR family.
"""

from __future__ import annotations

import json

import numpy as np
import pandas as pd

from core.config_io import ROOT, study_outputs
from core.stats.wild_cluster_bootstrap import WEBB_WEIGHTS, RestrictedWildClusterWald
from src.h4_coefficient_rotation import _prepare_stacked, build_design

N_SIM = 1000
N_BOOT_V1 = 499
N_BOOT = 299
ALPHA = 0.05


class H4Design:
    """The real H4 design plus the pieces needed to simulate from it."""

    def __init__(self) -> None:
        panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
        stacked, slopes, _ = _prepare_stacked(panel)
        self.y, self.X, self.names, clusters = build_design(stacked, slopes)
        idx = [i for i, nm in enumerate(self.names) if nm.endswith(":e7")]
        self.t = RestrictedWildClusterWald(self.X, clusters, idx)
        self.fit_null = self.t.hat_r @ self.y
        self.fit_full = self.t.hat @ self.y
        self.resid_null = self.y - self.fit_null
        resid_full = self.y - self.fit_full
        n, k, q = self.t.n, self.t.k, self.t.q
        self.sd_null = float(np.sqrt(self.resid_null @ self.resid_null / (n - (k - q))))
        self.sd_full = float(np.sqrt(resid_full @ resid_full / (n - k)))
        layer_cols = [i for i, nm in enumerate(self.names) if nm.startswith("layer_") and not nm.endswith(":e7")]
        layers = self.X[:, layer_cols]
        self.layers = np.column_stack([1 - layers.sum(1), layers])  # builders first
        self.e7 = self.X[:, self.names.index("e7")]

    def v1_p(self, y: np.ndarray, rng: np.random.Generator, n_boot: int = N_BOOT_V1) -> float:
        """v1 bootstrap p: unrestricted residuals, one fixed covariance for every draw."""
        t = self.t
        e = y - t.hat @ y
        v = rng.choice(WEBB_WEIGHTS, size=(n_boot, t.n_clusters))[:, t.cluster_codes]
        draws = (v * e) @ t.a.T
        inv = np.linalg.inv(np.cov(draws, rowvar=False))
        b = t.a @ y
        return float(np.mean(np.einsum("bj,jk,bk->b", draws, inv, draws) >= b @ inv @ b))


def rejection_rates(d: H4Design, draw, seed: int, n_sim: int) -> dict:
    from scipy.stats import chi2

    rng = np.random.default_rng(seed)
    v1, cr1, wcr = [], [], []
    for _ in range(n_sim):
        y = draw(rng)
        v1.append(d.v1_p(y, rng) < ALPHA)
        cr1.append(chi2.sf(d.t.wald(y)[0], d.t.q) < ALPHA)
        wcr.append(d.t.test(y, n_boot=N_BOOT, rng=rng)["p"] <= ALPHA)
    return {
        "v1_bootstrap": round(float(np.mean(v1)), 3),
        "cr1_chi2_labelled_cr2_in_v1": round(float(np.mean(cr1)), 3),
        "null_imposed_studentised": round(float(np.mean(wcr)), 3),
        "n_sim": n_sim,
    }


def scenarios(d: H4Design) -> dict:
    n, g = d.t.n, d.t.n_clusters
    codes = d.t.cluster_codes
    counts = d.layers.sum(0)
    layer_sd = d.layers @ np.sqrt((d.resid_null**2 @ d.layers) / np.maximum(counts, 1))

    def paired(rng):  # same-name noise correlated 0.5 across the two episodes
        z = np.sqrt(0.5) * rng.standard_normal(g)[codes] + np.sqrt(0.5) * rng.standard_normal(n)
        return d.fit_null + d.sd_null * z

    def layer_shock(rng):  # every layer gets its own surprise in each episode
        shocks = rng.standard_normal((2, d.layers.shape[1]))
        common = (d.layers * shocks[d.e7.astype(int)]).sum(1)
        return d.fit_null + d.sd_null * (rng.standard_normal(n) + 0.5 * common)

    return {
        "no_rotation_normal": lambda rng: d.fit_null + d.sd_null * rng.standard_normal(n),
        "no_rotation_paired_rho_0.5": paired,
        "no_rotation_t5": lambda rng: d.fit_null + d.sd_null * rng.standard_t(5, n) / np.sqrt(5 / 3),
        "no_rotation_noise_differs_by_layer": lambda rng: d.fit_null + layer_sd * rng.standard_normal(n),
        "no_rotation_shared_layer_shock_0.5sd": layer_shock,
        "rotation_as_estimated_power": lambda rng: d.fit_full + d.sd_full * rng.standard_normal(n),
    }


def main() -> None:
    d = H4Design()
    out = {
        "alpha": ALPHA,
        "design": {"rows": d.t.n, "parameters": d.t.k, "clusters": d.t.n_clusters, "tested": d.t.q},
        "n_boot": {"v1": N_BOOT_V1, "null_imposed": N_BOOT},
        "share_rejecting_at_5pct": {
            name: rejection_rates(d, draw, seed=100 + i, n_sim=N_SIM)
            for i, (name, draw) in enumerate(scenarios(d).items())
        },
    }
    path = study_outputs() / "exhibits" / "h4_size_power.json"
    path.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
