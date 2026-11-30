#!/usr/bin/env python3
"""Study 6 end to end (seed 7): episodes -> H1 -> H2 -> H3 -> 2026 descriptive -> charts -> ledger with BH.
Pre-registration: PREREG.md (commit 0304cf9; amendments A1 ff191db, A2 e38c69f)."""
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
import charts  # noqa: E402
import descriptive_2026  # noqa: E402
import episodes  # noqa: E402
import h1_retail  # noqa: E402
import h2_leadlag  # noqa: E402
import h3_rebalance  # noqa: E402
from common import OUT, SEED, Ledger  # noqa: E402

random.seed(SEED)
np.random.seed(SEED)


def main() -> int:
    E = episodes.episodes(episodes.load_ndx())
    E.to_csv(OUT / "episodes.csv", index=False)
    led = Ledger()
    h1 = h1_retail.run(led)
    h2 = h2_leadlag.run(led)
    h3 = h3_rebalance.run(led)
    P = h2_leadlag.weekly_panel()
    desc = descriptive_2026.run(led, P)
    extra = charts.run(h1, h2, h3, desc)
    T = led.save()
    h1_bh = float(T[(T.hypothesis == "H1") & (T.family == "BH")]["bh_p"].iloc[0])
    pk = T[(T.hypothesis == "H2") & (T.result == "peak lag")].iloc[0]

    def final(rule, bhp):
        if rule == "HOLDS" and bhp > 0.10:
            return "WEAK (HOLDS by rule, not robust to BH)"
        return rule
    res = dict(
        seed=SEED, n_episodes=len(E),
        h1=dict(**{k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in h1["primary"].items()},
                bh_p=h1_bh, final=final(h1["primary"]["rule_verdict"], h1_bh),
                aum_weighted=h1["aum_weighted"]["rule_verdict"], sox_variant=(h1["sox_variant"] or {}).get("rule_verdict")),
        h2=dict(peak_lag=h2["peak_lag"], peak_corr=h2["peak_corr"], peak_t=h2["peak_t"], peak_p=h2["peak_p"],
                bh_p=float(pk["bh_p"]), n=h2["n"], rule_verdict=h2["rule_verdict"], final=final(h2["rule_verdict"], float(pk["bh_p"])),
                fit=h2["fit"]),
        h3=dict(summary=h3["summary"], scenario=h3["scenario"].to_dict(orient="records")),
        desc_2026=desc["summary"], aaii_vs_flows=extra, n_trials=len(T),
    )
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
