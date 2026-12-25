"""H4 inference: the bootstrap must hold its size on the real H4 design."""

import numpy as np
import pandas as pd
import pytest

from core.stats.wild_cluster_bootstrap import (
    WEBB_WEIGHTS,
    RestrictedWildClusterWald,
    ols,
    wild_cluster_restricted_wald,
)
from src.h4_coefficient_rotation import cr1_sandwich
from src.h4_size_power_check import H4Design

ALPHA = 0.05


@pytest.fixture(scope="module")
def design() -> H4Design:
    return H4Design()


def test_design_is_the_published_one(design):
    assert (design.t.n, design.t.k, design.t.n_clusters, design.t.q) == (72, 24, 36, 11)


def test_false_positive_rate_on_this_design(design):
    """No rotation in the data: the corrected test stays near 5%, the v1 test does not."""
    rng = np.random.default_rng(2026)
    n_sim = 1000
    new, old = [], []
    for i in range(n_sim):
        y = design.fit_null + design.sd_null * rng.standard_normal(design.t.n)
        new.append(design.t.test(y, n_boot=199, rng=rng)["p"] <= ALPHA)
        if i < 200:
            old.append(design.v1_p(y, rng, n_boot=199) < ALPHA)
    # binomial SE at 5% with 1,000 runs is 0.7 points
    assert 0.02 <= np.mean(new) <= 0.08
    assert np.mean(old) > 0.60


def test_observed_wald_matches_cr1_sandwich(design):
    beta = ols(design.y, design.X)[0]
    clusters = design.t.cluster_codes
    v = cr1_sandwich(design.y, design.X, clusters, beta)
    idx = design.t.test_idx
    b = beta[idx]
    expected = b @ np.linalg.solve(v[np.ix_(idx, idx)], b)
    assert design.t.wald(design.y)[0] == pytest.approx(expected, rel=1e-6)
    assert expected == pytest.approx(26.7148, abs=1e-3)


def test_matches_a_plain_loop():
    """The vectorised bootstrap equals a textbook loop on the same weights."""
    rng = np.random.default_rng(3)
    n, g = 60, 15
    cl = np.repeat(np.arange(g), n // g)
    X = np.column_stack([np.ones(n), rng.standard_normal((n, 3))])
    y = X @ [1.0, 0.5, 0.2, 0.0] + rng.standard_normal(g)[cl] + rng.standard_normal(n)
    idx, n_boot, seed = [2, 3], 99, 11

    def wald(yy):
        b = ols(yy, X)[0]
        v = cr1_sandwich(yy, X, cl, b)[np.ix_(idx, idx)]
        return b[idx] @ np.linalg.solve(v, b[idx])

    b_r, e_r, _ = ols(y, X[:, :2])
    w = np.random.default_rng(seed).choice(WEBB_WEIGHTS, size=(n_boot, g))
    n_ge = sum(wald(X[:, :2] @ b_r + e_r * w[b][cl]) >= wald(y) for b in range(n_boot))
    got = wild_cluster_restricted_wald(y, X, cl, idx, n_boot=n_boot, seed=seed)
    assert got["n_ge"] == n_ge
    assert got["p"] == pytest.approx((1 + n_ge) / (n_boot + 1))


def test_detects_a_large_effect():
    rng = np.random.default_rng(5)
    cl = np.repeat(np.arange(30), 4)
    x = rng.standard_normal(120)
    y = 1.5 * x + rng.standard_normal(120)
    X = np.column_stack([np.ones(120), x])
    assert wild_cluster_restricted_wald(y, X, cl, [1], n_boot=999)["p"] < 0.01


@pytest.mark.parametrize(
    "X, cl",
    [
        (np.ones((6, 2)), np.arange(6)),  # rank deficient
        (np.eye(4), np.arange(4)),  # saturated
        (np.column_stack([np.ones(6), np.arange(6.0)]), np.zeros(6)),  # one cluster
    ],
)
def test_refuses_untestable_designs(X, cl):
    with pytest.raises(ValueError):
        RestrictedWildClusterWald(X, cl, [1])


def test_published_h4_result_is_a_non_rejection():
    from core.config_io import study_outputs

    ledger = pd.read_csv(study_outputs() / "tests_run.csv").set_index("test_id")
    row = ledger.loc["H4_WALD_E6_E7"]
    assert row["status"] == "FAIL_TO_REJECT"
    assert float(row["raw_p"]) == pytest.approx(0.17, abs=0.02)
    assert float(row["bh_p"]) > 0.10


def test_unrestricted_bootstrap_does_not_offer_a_test_p():
    """Its p-values over-reject, so the key must say so and never be plain ``p``."""
    from core.stats.wild_cluster_bootstrap import wild_cluster_bootstrap

    rng = np.random.default_rng(7)
    X = np.column_stack([np.ones(24), rng.normal(size=24)])
    out = wild_cluster_bootstrap(rng.normal(size=24), X, np.repeat(np.arange(6), 4), n_boot=19)
    assert "p" not in out
    assert out["p_descriptive_not_a_test"].shape == (2,)
