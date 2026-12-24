"""Does any H3 conclusion change under a null-imposed, studentised bootstrap?

H3 quotes percentile p-values from ``wild_cluster_bootstrap``, which does not
impose the null. This recomputes the crowding and valuation PC1 p-values with
``RestrictedWildClusterWald`` on the same designs and GICS clusters, and reruns the
Romano-Wolf stepdown on them. Diagnostic: the H3 exhibits are not overwritten.

Writes ``outputs/exhibits/h3_pvalue_check.csv``.
"""

from __future__ import annotations

import pandas as pd

from core.config_io import ROOT, study_outputs
from core.stats.romano_wolf import romano_wolf_stepdown_pvalues
from core.stats.wild_cluster_bootstrap import design_matrix, wild_cluster_restricted_wald
from src.h3_panel_regression import load_gics, prepare_episode

N_BOOT = 9999


def main() -> pd.DataFrame:
    exhibits = study_outputs() / "exhibits"
    panel = pd.read_parquet(ROOT / "data" / "processed" / "panel.parquet")
    published = pd.read_csv(exhibits / "h3_primary_by_episode.csv").set_index("episode")
    gics = load_gics()
    rows = []
    for i, (eid, g) in enumerate(sorted(panel.groupby("episode"), key=lambda x: x[0])):
        design, info = prepare_episode(g, impute=False)
        # a layer with no complete-case name is an all-zero column: dropping it leaves the fit unchanged
        cols = [c for c in info["primary_cols"] if design[c].any()]
        y, X, names = design_matrix(design, cols)
        clusters = design["ticker"].map(lambda t: gics.get(t, "UNKNOWN")).to_numpy()
        for j, block in enumerate(("crowding_pc1", "valuation_pc1")):
            row = {
                "episode": eid,
                "block": block,
                "n": len(y),
                "n_clusters": len(set(clusters)),
                "resid_df": X.shape[0] - X.shape[1],
                "p_published": float(published.loc[eid, f"p_{block}"]),
            }
            try:
                row["p_null_imposed"] = wild_cluster_restricted_wald(
                    y, X, clusters, [names.index(block)], n_boot=N_BOOT, seed=700 + 10 * i + j
                )["p"]
                row["note"] = ""
            except ValueError as e:
                row["p_null_imposed"] = float("nan")
                row["note"] = f"not testable: {e}"
            rows.append(row)
    out = pd.DataFrame(rows)
    # same inputs as the P7 stepdown: E3 to E7 only
    use = out[~out["episode"].isin(["E1", "E2"])]
    rw = romano_wolf_stepdown_pvalues(
        {f"{r.episode}_{r.block}": r.p_null_imposed for r in use.itertuples()}, rho=0.4, seed=717
    ).set_index("test")["rw_p"]
    out["rw_p_null_imposed"] = [rw.get(f"{r.episode}_{r.block}", float("nan")) for r in out.itertuples()]
    out.to_csv(exhibits / "h3_pvalue_check.csv", index=False)
    print(out.to_string(index=False))
    return out


if __name__ == "__main__":
    main()
