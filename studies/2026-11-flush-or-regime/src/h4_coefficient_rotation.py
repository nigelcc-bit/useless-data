"""H4: did the driver rotate between October and November 2026 (E6 vs E7)?

Design (unchanged since v1): stack E6 and E7 (same names), regress episode
return on the H3 primary regressors plus each slope x E7 dummy. Cluster by
**name** (36 clusters). Test all slope interactions = 0 (11 df). Intercepts and
episode levels are free. log_mkt_cap is centred and scaled first.

Inference (changed in v2, 2026-12-24, see REVISIONS.md): null-imposed,
studentised wild cluster bootstrap (Webb weights, CR1 recomputed per draw). The
v1 bootstrap did not impose the null and compared every draw with one fixed
covariance matrix; on data with no rotation it rejected at 5% in about 80% of
runs (``src.h4_size_power_check``). The v1 numbers are still computed here, for
the audit trail only, and never carry the decision.

The earlier separate-episode GICS-cluster Wald was numerically degenerate
(layer dummies nested in single GICS clusters). That run is INVALID.
The post-hoc 4-df "core" Wald is DEVIATION_FROM_SPEC / EXPLORATORY and
must not carry the decision.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from core.config_io import ROOT, study_outputs
from src.h3_panel_regression import load_gics, prepare_episode
from core.stats.wild_cluster_bootstrap import (
    WEBB_WEIGHTS,
    ols,
    wild_cluster_restricted_wald,
)

STATUS = "RUNNING"
NULL = "H3 coefficient vector is stable across Oct 2026 and Nov 2026 episodes."
FALSIFIER = "Wald test fails to reject at 5% → treat as one regime."
REQUIRES_FROM_H3 = ["layer_dummy_block", "funding_block", "crowding_block"]
N_BOOT = 9999  # null-imposed bootstrap (v2)
N_BOOT_V1 = 999  # v1 procedure, audit only
ALPHA = 0.05
SLOPE_CORE = ["crowding_pc1", "valuation_pc1", "funding_pc1", "log_mkt_cap"]


def _prepare_stacked(panel: pd.DataFrame) -> tuple[pd.DataFrame, list[str], dict]:
    """Stack E6/E7 complete cases on the intersection of names."""
    g6 = panel.loc[panel["episode"] == "E6"]
    g7 = panel.loc[panel["episode"] == "E7"]
    d6, info6 = prepare_episode(g6, impute=False)
    d7, info7 = prepare_episode(g7, impute=False)

    # Common names present in both complete-case designs
    names = sorted(set(d6["ticker"]) & set(d7["ticker"]))
    d6 = d6.loc[d6["ticker"].isin(names)].copy()
    d7 = d7.loc[d7["ticker"].isin(names)].copy()

    # Layer columns = union
    layer_cols = sorted(
        {c for c in list(d6.columns) + list(d7.columns) if c.startswith("layer_")}
    )
    slopes = SLOPE_CORE + layer_cols
    for df in (d6, d7):
        for c in layer_cols:
            if c not in df.columns:
                df[c] = 0.0

    # Center and scale log_mkt_cap on the stacked sample (pooled)
    mcap = pd.concat([d6["log_mkt_cap"], d7["log_mkt_cap"]], ignore_index=True)
    mu, sd = float(mcap.mean()), float(mcap.std(ddof=0))
    if sd == 0 or not np.isfinite(sd):
        sd = 1.0
    for df in (d6, d7):
        df["log_mkt_cap"] = (df["log_mkt_cap"] - mu) / sd

    d6["e7"] = 0.0
    d7["e7"] = 1.0
    stacked = pd.concat([d6, d7], ignore_index=True)

    meta = {
        "n_names": len(names),
        "n_rows": len(stacked),
        "n_E6": int((stacked["e7"] == 0).sum()),
        "n_E7": int((stacked["e7"] == 1).sum()),
        "log_mkt_cap_mu": mu,
        "log_mkt_cap_sd": sd,
        "names": names,
        "layer_cols": layer_cols,
        "slopes": slopes,
    }
    return stacked, slopes, meta


def build_design(stacked: pd.DataFrame, slopes: list[str]) -> tuple[np.ndarray, np.ndarray, list[str], np.ndarray]:
    """y, X, coef_names, clusters(by ticker).

    Columns: intercept, e7 (episode level), slopes, slopes×e7.
    """
    y = stacked["episode_return"].to_numpy(dtype=float)
    e7 = stacked["e7"].to_numpy(dtype=float)
    parts = [np.ones(len(stacked)), e7]
    names = ["intercept", "e7"]
    S = stacked[slopes].to_numpy(dtype=float)
    for j, s in enumerate(slopes):
        parts.append(S[:, j])
        names.append(s)
    for j, s in enumerate(slopes):
        parts.append(S[:, j] * e7)
        names.append(f"{s}:e7")
    X = np.column_stack(parts)
    clusters = stacked["ticker"].astype(str).to_numpy()
    return y, X, names, clusters


def cr1_sandwich(y: np.ndarray, X: np.ndarray, clusters: np.ndarray, beta: np.ndarray) -> np.ndarray:
    """CR1 cluster-robust variance (cluster by name). Called ``cr2_sandwich`` in v1; it was never CR2."""
    resid = y - X @ beta
    uniq = pd.unique(clusters)
    g = len(uniq)
    n, k = X.shape
    meat = np.zeros((k, k))
    for c in uniq:
        idx = np.where(clusters == c)[0]
        Xi, ei = X[idx], resid[idx]
        score = Xi.T @ ei
        meat += np.outer(score, score)
    # CR1 finite-sample: (G/(G-1)) * ((n-1)/(n-k))
    xtx_inv = np.linalg.pinv(X.T @ X)
    scale = (g / max(g - 1, 1)) * ((n - 1) / max(n - k, 1))
    return scale * xtx_inv @ meat @ xtx_inv


def wild_cluster_cov(
    y: np.ndarray,
    X: np.ndarray,
    clusters: np.ndarray,
    n_boot: int = N_BOOT_V1,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """v1 procedure: unrestricted Webb bootstrap; returns beta, boot draws, cov.

    Not a valid test on this design (see the module docstring). Audit only.
    """
    rng = np.random.default_rng(seed)
    beta, resid, _ = ols(y, X)
    uniq = pd.unique(clusters)
    g = len(uniq)
    boot = np.zeros((n_boot, X.shape[1]))
    cidx = {c: np.where(clusters == c)[0] for c in uniq}
    for b in range(n_boot):
        w = rng.choice(WEBB_WEIGHTS, size=g, replace=True)
        resid_star = resid.copy()
        for i, c in enumerate(uniq):
            resid_star[cidx[c]] = resid[cidx[c]] * w[i]
        y_star = X @ beta + resid_star
        boot[b] = ols(y_star, X)[0]
    cov = np.cov(boot, rowvar=False)
    return beta, boot, cov


def wald_interactions(
    beta: np.ndarray,
    cov: np.ndarray,
    names: list[str],
    boot: np.ndarray | None = None,
) -> dict:
    """Wald test that all slope×e7 coefficients are zero, against ONE fixed ``cov``.

    ``p_wild_boot`` is the v1 bootstrap p: draws are not studentised. Audit only.
    """
    from scipy.stats import chi2

    idx = [i for i, n in enumerate(names) if n.endswith(":e7")]
    b = beta[idx]
    v = cov[np.ix_(idx, idx)]
    cond = float(np.linalg.cond(v)) if v.size else float("inf")
    ridge = 1e-12 * float(np.trace(v) / max(len(idx), 1))
    inv = np.linalg.pinv(v + ridge * np.eye(len(idx)))
    w = float(b @ inv @ b)
    df = len(idx)
    p = float(chi2.sf(w, df))
    # v1 bootstrap p: recentred draws, every one weighed by the same cov
    p_boot = float("nan")
    if boot is not None and len(boot):
        # recentring is not the same as imposing the null when generating draws
        boot_int = boot[:, idx] - b
        wb = []
        for row in boot_int:
            wb.append(float(row @ inv @ row))
        wb = np.asarray(wb)
        p_boot = float(np.mean(wb >= w))
    return {
        "wald_stat": w,
        "df": df,
        "p_chi2": p,
        "p_wild_boot": p_boot,
        "cond": cond,
        "interaction_idx": idx,
    }


def classical_f(y: np.ndarray, X: np.ndarray, idx: list[int]) -> dict:
    """Homoskedastic F test that the ``idx`` coefficients are zero (cross-check, no clustering)."""
    from scipy.stats import f as f_dist

    n, k = X.shape
    e_u = ols(y, X)[1]
    e_r = ols(y, np.delete(X, idx, axis=1))[1]
    q = len(idx)
    f = float(((e_r @ e_r - e_u @ e_u) / q) / (e_u @ e_u / (n - k)))
    return {"f": f, "df1": q, "df2": n - k, "p": float(f_dist.sf(f, q, n - k))}


def diagnose_layer_gics_nesting(panel: pd.DataFrame) -> pd.DataFrame:
    """For each layer dummy, list GICS sub-industry clusters spanned (E6∪E7 listed)."""
    gics = load_gics()
    sub = panel.loc[
        panel["episode"].isin(["E6", "E7"])
        & panel["listed_at_start"]
        & panel["edgar_eligible"]
    ].copy()
    sub["gics"] = sub["ticker"].map(lambda t: gics.get(t, "UNKNOWN"))
    rows = []
    for layer, g in sub.groupby("layer"):
        clusters = sorted(g["gics"].dropna().unique())
        tickers = sorted(g["ticker"].unique())
        rows.append(
            {
                "layer": layer,
                "n_tickers": len(tickers),
                "n_gics_clusters": len(clusters),
                "gics_clusters": "; ".join(clusters),
                "nested_in_single_gics": len(clusters) == 1,
                "tickers": ",".join(tickers),
            }
        )
    return pd.DataFrame(rows).sort_values("layer")


def run() -> dict:
    exhibits = study_outputs() / "exhibits"
    exhibits.mkdir(parents=True, exist_ok=True)
    panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")

    # --- degeneracy diagnosis ---
    nesting = diagnose_layer_gics_nesting(panel)
    nesting.to_csv(exhibits / "h4_layer_gics_nesting.csv", index=False)
    n_nested = int(nesting["nested_in_single_gics"].sum())
    print("=== Layer ⊃ GICS nesting (E6∪E7) ===")
    print(nesting.to_string(index=False))
    print(f"Layers nested in a single GICS cluster: {n_nested}/{len(nesting)}")

    # --- frozen stacked design ---
    stacked, slopes, meta = _prepare_stacked(panel)
    y, X, names, clusters = build_design(stacked, slopes)
    cond_x = float(np.linalg.cond(X.T @ X))
    int_idx = [i for i, nm in enumerate(names) if nm.endswith(":e7")]
    primary = wild_cluster_restricted_wald(y, X, clusters, int_idx, n_boot=N_BOOT, seed=417)
    f_check = classical_f(y, X, int_idx)

    # v1 procedure, kept for the audit trail only
    beta, boot, cov_v1 = wild_cluster_cov(y, X, clusters, n_boot=N_BOOT_V1, seed=417)
    cov_cr1 = cr1_sandwich(y, X, clusters, beta)
    wald_v1 = wald_interactions(beta, cov_v1, names, boot=boot)
    wald_cr1 = wald_interactions(beta, cov_cr1, names, boot=None)

    # Per-interaction null-imposed bootstrap p, then Holm. CR1 intervals use t(G-1)
    # and are descriptive: CR1 is itself too narrow on this design.
    from scipy.stats import t as t_dist

    t_crit = float(t_dist.ppf(0.975, meta["n_names"] - 1))
    int_rows = []
    for j, i in enumerate(int_idx):
        se = float(np.sqrt(cov_cr1[i, i]))
        one = wild_cluster_restricted_wald(y, X, clusters, [i], n_boot=N_BOOT, seed=4170 + j)
        int_rows.append(
            {
                "interaction": names[i],
                "coef": float(beta[i]),
                "se_cr1": se,
                "ci95_lo_cr1": float(beta[i] - t_crit * se),
                "ci95_hi_cr1": float(beta[i] + t_crit * se),
                "p_wcr": one["p"],
                "n_boot": one["n_boot"],
            }
        )
    int_df = pd.DataFrame(int_rows)
    # Holm adjustment across 11 interactions
    order = np.argsort(int_df["p_wcr"].to_numpy())
    m = len(int_df)
    holm = np.empty(m)
    prev = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, (m - rank) * float(int_df.iloc[idx]["p_wcr"]))
        adj = max(adj, prev)  # enforce monotonicity
        holm[idx] = adj
        prev = adj
    int_df["p_holm"] = holm
    int_df["sig_holm_05"] = int_df["p_holm"] < ALPHA
    int_df.to_csv(exhibits / "h4_slope_interactions_ci.csv", index=False)

    # All coefficients for audit
    pd.DataFrame(
        {"coef": names, "beta": beta, "se_cr1": np.sqrt(np.diag(cov_cr1))}
    ).to_csv(exhibits / "h4_stacked_coefficients.csv", index=False)

    p = primary["p"]
    rejected = p < ALPHA
    if rejected:
        decision = "REJECT stability @5%: do not pool E6 and E7"
        status = "REJECT"
    else:
        decision = (
            "FAIL TO REJECT stability @5%: treat E6 and E7 as one regime (pre-registered rule). "
            "Low power: rotation is unproven, not disproved"
        )
        status = "FAIL_TO_REJECT"

    shap = pd.read_csv(exhibits / "h3_shapley_r2_e5_e7.csv")
    fund_e6 = float(shap.loc[(shap.episode == "E6") & (shap.block == "funding"), "shapley_r2"].iloc[0])
    rotation = {
        "null_rejected": rejected,
        "pre_registered_alt_funding_dominates_october": {
            "supported": False,
            "funding_shapley_E6": fund_e6,
            "note": "Pre-registered alternative 'funding dominates October' NOT supported (funding Shapley E6 = 0.011).",
        },
        "outcome_2_triggered": rejected,
        "outcome_2_text": (
            "If H4 rejects stability and the layer dummy dominates in November → "
            "profit pool moved toward builders; a book with zero builder exposure "
            "is one bet expressed ten ways."
        ),
    }

    # --- Robustness EXPLORATORY ---
    # (a) ORCL coded as neocloud
    panel_orcl = panel.copy()
    panel_orcl.loc[panel_orcl["ticker"] == "ORCL", "layer"] = "neoclouds"
    stacked_o, slopes_o, meta_o = _prepare_stacked(panel_orcl)
    # (b) within-episode z-scored returns
    stacked_z = stacked.copy()
    for ep_flag in (0.0, 1.0):
        mask = stacked_z["e7"] == ep_flag
        mu = stacked_z.loc[mask, "episode_return"].mean()
        sd = stacked_z.loc[mask, "episode_return"].std(ddof=0)
        stacked_z.loc[mask, "episode_return"] = (stacked_z.loc[mask, "episode_return"] - mu) / (sd if sd else 1.0)

    robust = {}
    for key, st, sl, seed in (
        ("orcl_as_neocloud", stacked_o, slopes_o, 418),
        ("zscore_returns", stacked_z, slopes, 419),
    ):
        y_r, X_r, names_r, cl_r = build_design(st, sl)
        idx_r = [i for i, nm in enumerate(names_r) if nm.endswith(":e7")]
        joint = wild_cluster_restricted_wald(y_r, X_r, cl_r, idx_r, n_boot=N_BOOT, seed=seed)
        cs = names_r.index("layer_compute_semis:e7")
        one = wild_cluster_restricted_wald(y_r, X_r, cl_r, [cs], n_boot=N_BOOT, seed=seed + 1000)
        b_v1, boot_v1, c_v1 = wild_cluster_cov(y_r, X_r, cl_r, n_boot=N_BOOT_V1, seed=seed)
        robust[key] = {
            "wald_cr1": joint["wald_cr1"],
            "p_wcr": joint["p"],
            "n_boot": joint["n_boot"],
            "rejects_5pct": joint["p"] < ALPHA,
            "compute_semis_e7_coef": float(b_v1[cs]),
            "compute_semis_e7_p_wcr": one["p"],
            "v1_p_wild_boot_invalid": wald_interactions(b_v1, c_v1, names_r, boot=boot_v1)["p_wild_boot"],
        }
    (exhibits / "h4_robustness.json").write_text(json.dumps(robust, indent=2))

    power_caveat = (
        f"Stacked N={meta['n_rows']} ({meta['n_names']} names × 2). "
        f"k_slopes={len(slopes)}; interaction df={primary['df']}. "
        f"Name clusters={meta['n_names']}. Design XtX cond={cond_x:.2e}. "
        f"The corrected test finds a rotation of the estimated size only about a third of the "
        f"time (h4_size_power.json). A non-rejection does not prove equality."
    )

    summary = {
        "status_primary": status,
        "null": NULL,
        "falsifier": FALSIFIER,
        "method": "stacked_slope_x_E7_null_imposed_studentised_wild_cluster_by_name",
        "n_names": meta["n_names"],
        "n_rows": meta["n_rows"],
        "n_E6": meta["n_E6"],
        "n_E7": meta["n_E7"],
        "k_slopes": len(slopes),
        "interaction_df": primary["df"],
        "design_XtX_cond": cond_x,
        "wald_stat_cr1": primary["wald_cr1"],
        "wald_p_wcr": p,
        "wald_p_wcr_n_ge": primary["n_ge"],
        "wald_p_wcr_n_boot": primary["n_boot"],
        "classical_f_check": f_check,
        "pool_allowed": not rejected,
        "decision": decision,
        "v1_procedure_invalid": {
            "note": (
                "Audit only. The v1 bootstrap did not impose the null and used one fixed "
                "covariance for all draws; the CR1 chi-square check (labelled CR2 in v1) "
                "also over-rejects. Rates in h4_size_power.json."
            ),
            "wald_stat": wald_v1["wald_stat"],
            "p_wild_boot": wald_v1["p_wild_boot"],
            "n_boot": N_BOOT_V1,
            "cr1_wald_stat": wald_cr1["wald_stat"],
            "cr1_p_chi2": wald_cr1["p_chi2"],
        },
        "power_caveat": power_caveat,
        "rotation": rotation,
        "robustness": robust,
        "prior_run": {
            "label": "FROZEN_TEST_INVALID_numerically_degenerate",
            "note": (
                "Separate-episode GICS-cluster Wald produced singular/ill-conditioned "
                "covariance because several layer dummies nest in a single GICS "
                f"sub-industry ({n_nested}/{len(nesting)} layers). That run is void."
            ),
        },
        "core_wald_posthoc": {
            "label": "DEVIATION_FROM_SPEC",
            "status": "EXPLORATORY",
            "note": (
                "4-df core Wald (PC1s+mcap) chosen after frozen test failed — "
                "logged in tests_run but must not carry the H4 decision."
            ),
            "wald_p": 0.012170556151991975,
        },
        "layer_gics_nested_count": n_nested,
        "coef_names": names,
    }
    (exhibits / "h4_wald_summary.json").write_text(json.dumps(summary, indent=2))

    print("\n=== H4 stacked Wald (cluster by name; null-imposed, studentised bootstrap) ===")
    print(f"p = {p:.4f} ({primary['n_ge']} of {primary['n_boot']}); classical F p = {f_check['p']:.4f}")
    print(json.dumps({k: summary[k] for k in ("decision", "rotation", "robustness")}, indent=2))
    print("\nSlope × E7 interactions (Holm):")
    print(int_df[["interaction", "coef", "p_wcr", "p_holm", "sig_holm_05"]].to_string(index=False))
    print("\nPOWER CAVEAT:", power_caveat)

    # tests_run
    tests_path = study_outputs() / "tests_run.csv"
    tests = pd.read_csv(tests_path) if tests_path.exists() else pd.DataFrame()
    drop_ids = (
        "H4_WALD_E6_E7",
        "H4_WALD_E6_E7_V1",
        "H4_CORE_WALD_EXPLORATORY",
        "H4_PRIOR_GICS_WALD_INVALID",
        "H4_ROBUST_ORCL_NEOCLOUD",
        "H4_ROBUST_ZSCORE_RETURNS",
    )
    pos = len(tests)
    if len(tests):
        is_h4 = tests["test_id"].isin(drop_ids)
        pos = int(np.argmax(is_h4.to_numpy())) if is_h4.any() else len(tests)
        tests = tests[~is_h4]
    extra = pd.DataFrame(
        [
            {
                "test_id": "H4_WALD_E6_E7",
                "hypothesis": "H4",
                "description": (
                    "Stacked slope×E7 Wald; cluster by name; null-imposed studentised Webb wild bootstrap (v2)"
                ),
                "status": status,
                "raw_p": p,
                "bh_p": "",
                "effect": primary["wald_cr1"],
                "n": meta["n_rows"],
                "notes": (
                    f"v2 inference, see REVISIONS.md; {primary['n_ge']} of {primary['n_boot']} draws; "
                    f"classical F p={f_check['p']:.4g}; outcome#2 {'triggered' if rejected else 'not triggered'}; "
                    f"funding Shapley E6={fund_e6:.3f} (alt NOT supported); {power_caveat}"
                ),
            },
            {
                "test_id": "H4_WALD_E6_E7_V1",
                "hypothesis": "H4",
                "description": "v1 inference: unrestricted Webb bootstrap against one fixed covariance",
                "status": "SUPERSEDED",
                "raw_p": f"< 0.001 (0 of {N_BOOT_V1})",
                "bh_p": "",
                "effect": wald_v1["wald_stat"],
                "n": meta["n_rows"],
                "notes": (
                    "Invalid: rejects at 5% in about 80% of no-rotation simulations (h4_size_power.json). "
                    f"CR1 chi-square check (labelled CR2 in v1) p={wald_cr1['p_chi2']:.4g}"
                ),
            },
            {
                "test_id": "H4_PRIOR_GICS_WALD_INVALID",
                "hypothesis": "H4",
                "description": "Prior separate-episode GICS-cluster Wald",
                "status": "FROZEN_TEST_INVALID",
                "raw_p": "",
                "bh_p": "",
                "effect": 20208.577290001325,
                "n": 72,
                "notes": summary["prior_run"]["note"],
            },
            {
                "test_id": "H4_CORE_WALD_EXPLORATORY",
                "hypothesis": "H4",
                "description": "Post-hoc 4-df core Wald (PC1s+mcap) after frozen test failed",
                "status": "EXPLORATORY",
                "raw_p": 0.012170556151991975,
                "bh_p": "",
                "effect": 12.823620805502404,
                "n": 72,
                "notes": "DEVIATION_FROM_SPEC — must not carry H4 decision",
            },
            {
                "test_id": "H4_ROBUST_ORCL_NEOCLOUD",
                "hypothesis": "H4",
                "description": "ORCL coded as neocloud (spec dual-code sensitivity)",
                "status": "EXPLORATORY",
                "raw_p": robust["orcl_as_neocloud"]["p_wcr"],
                "bh_p": "",
                "effect": robust["orcl_as_neocloud"]["compute_semis_e7_coef"],
                "n": meta_o["n_rows"],
                "notes": json.dumps(robust["orcl_as_neocloud"]),
            },
            {
                "test_id": "H4_ROBUST_ZSCORE_RETURNS",
                "hypothesis": "H4",
                "description": "Within-episode z-scored returns; same stacked Wald",
                "status": "EXPLORATORY",
                "raw_p": robust["zscore_returns"]["p_wcr"],
                "bh_p": "",
                "effect": robust["zscore_returns"]["compute_semis_e7_coef"],
                "n": meta["n_rows"],
                "notes": json.dumps(robust["zscore_returns"]),
            },
        ]
    )
    # keep the H4 rows where they were, so the ledger diff shows only what changed
    pd.concat([tests.iloc[:pos], extra, tests.iloc[pos:]], ignore_index=True).to_csv(tests_path, index=False)
    return summary


def main() -> None:
    run()


if __name__ == "__main__":
    main()
