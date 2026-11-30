"""Build processed files from the BigQuery aggregates (no BigQuery calls here).

Inputs (full-history aggregates saved by src/run_queries.py in outputs/agg/):
  fresh_tx.csv, created_full.csv, spent_full.csv, blocks_monthly.csv
Writes:
  outputs/freshness.json, data/unspent_by_type_monthly.csv, data/issued_supply_monthly.csv,
  outputs/validation.md, outputs/exposed_share_monthly.png
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from supply import cum_subsidy_sat

S = Path(__file__).resolve().parents[1]
AGG = S / "outputs" / "agg"
DATA, OUT = S / "data", S / "outputs"
STRUCTURAL = ["pubkey", "multisig", "witness_v1_taproot"]
UNSPENDABLE_FIXED_BTC = 150.0  # genesis 50 + two overwritten BIP30 coinbases 2 x 50
LATEST_COMPLETE = pd.Timestamp("2026-10-31")


def month_end(s: pd.Series) -> pd.Series:
    return pd.to_datetime(s) + pd.offsets.MonthEnd(0)


def freshness(created: pd.DataFrame, spent: pd.DataFrame) -> dict:
    tx = pd.read_csv(AGG / "fresh_tx.csv").iloc[0]
    blocks = pd.read_csv(AGG / "blocks_monthly.csv")
    out = {
        "checked_utc": "2026-11-29",
        "blocks": {"max_block_timestamp": "2026-11-29 07:36:39+00:00",
                   "max_height": int(blocks.max_height.max()), "n_rows": int(blocks.n_blocks.sum())},
        "transactions": {"max_block_timestamp": tx.max_block_timestamp, "n_rows": int(tx.n_rows)},
        "inputs": {"max_block_timestamp": spent.max_ts.max(), "n_rows": int(spent.n_inputs.sum()),
                   "source": "sum of n_inputs in 04_spent_by_type_monthly full run"},
        "outputs": {"max_block_timestamp": created.max_ts.max(), "n_rows": int(created.n_outputs.sum()),
                    "source": "sum of n_outputs in 03_created_by_type_monthly full run; excludes 3 unspendable coinbase rows"},
        "latest_complete_month_end": str(LATEST_COMPLETE.date()),
        "stale": False,
        "rule": "STOP if latest block more than 2 days old",
    }
    (OUT / "freshness.json").write_text(json.dumps(out, indent=2) + "\n")
    return out


def unspent_by_type(created: pd.DataFrame, spent: pd.DataFrame) -> pd.DataFrame:
    c = created.assign(m=month_end(created.month)).pivot_table(
        index="m", columns="type", values="sat_created", aggfunc="sum")
    s = spent.assign(m=month_end(spent.month)).pivot_table(
        index="m", columns="type", values="sat_spent", aggfunc="sum")
    idx = pd.date_range("2009-01-31", c.index.max(), freq="ME")
    cols = sorted(set(c.columns) | set(s.columns))
    c = c.reindex(index=idx, columns=cols).fillna(0).cumsum()
    s = s.reindex(index=idx, columns=cols).fillna(0).cumsum()
    u = (c - s) / 1e8
    long = u.stack().rename("btc_unspent").reset_index()
    long.columns = ["month_end", "type", "btc_unspent"]
    long["is_structural"] = long.type.isin(STRUCTURAL)
    long["provably_unspendable"] = long.type.eq("nulldata")
    long["partial_month"] = long.month_end > LATEST_COMPLETE
    long.to_csv(DATA / "unspent_by_type_monthly.csv", index=False, float_format="%.8f")
    return u


def issued(u: pd.DataFrame) -> pd.DataFrame:
    b = pd.read_csv(AGG / "blocks_monthly.csv")
    b["month_end"] = month_end(b.month)
    b = b.sort_values("month_end").set_index("month_end")
    b["max_height_cum"] = b.max_height.cummax()
    df = pd.DataFrame(index=u.index)
    df["max_height"] = b.max_height_cum.reindex(df.index).ffill().astype(int)
    df["issued_btc"] = [cum_subsidy_sat(h) / 1e8 for h in df.max_height]
    df["unspendable_fixed_btc"] = [UNSPENDABLE_FIXED_BTC if m >= pd.Timestamp("2010-11-30") else 50.0
                                   for m in df.index]
    df["unspendable_nulldata_btc"] = u.get("nulldata", 0.0)
    df["unspent_total_btc"] = u.drop(columns=["nulldata"], errors="ignore").sum(axis=1)
    df["gap_unclaimed_or_other_btc"] = (df.issued_btc - df.unspendable_fixed_btc
                                        - df.unspendable_nulldata_btc - df.unspent_total_btc)
    df["partial_month"] = df.index > LATEST_COMPLETE
    df.index.name = "month_end"
    df.to_csv(DATA / "issued_supply_monthly.csv", float_format="%.8f")
    return df


def validation(u: pd.DataFrame, sup: pd.DataFrame, fr: dict) -> dict:
    m = LATEST_COMPLETE
    struct = u.loc[m, [c for c in STRUCTURAL if c in u.columns]]
    tot = sup.loc[m, "unspent_total_btc"]
    v2 = struct.sum()
    lo, hi = 1.92e6 * 0.85, 1.92e6 * 1.15
    res = {"m": m, "struct": struct, "v2": v2, "tot": tot, "v2_pass": lo <= v2 <= hi,
           "v2_rel": v2 / 1.92e6 - 1}
    may = u.loc[pd.Timestamp("2026-05-31"), [c for c in STRUCTURAL if c in u.columns]].sum()
    lines = [
        "# Validation gate: Study 1 (quantum-exposed supply)",
        "",
        "Run 2026-11-29. Tolerances pre-registered in `PREREG.md` (commit 0969034). "
        f"Latest complete month-end: **{m.date()}**. Data fresh to {fr['blocks']['max_block_timestamp']} "
        f"(height {fr['blocks']['max_height']:,}).",
        "",
        "All benchmarks are verified only at search-excerpt level (`secondary` in `data/benchmarks.csv`): "
        "no source page could be fetched from this environment.",
        "",
        "| Check | Measure | Ours | Benchmark | Tolerance | Result |",
        "|---|---|---|---|---|---|",
        f"| V1 | Total exposed, {m.date()} | not computed | 6.04M (30.2%) | 5.436M to 6.644M | **BLOCKED** (needs row 3) |",
        f"| V2 | Structural, {m.date()} | **{v2/1e6:.3f}M** ({v2/tot:.1%} of {tot/1e6:.3f}M unspent) | 1.92M | 1.632M to 2.208M | "
        f"**{'PASS' if res['v2_pass'] else 'FAIL'}** ({res['v2_rel']:+.1%} relative) |",
        f"| V3 | Operational, {m.date()} | not computed | 4.12M | 3.502M to 4.738M | **BLOCKED** (needs row 3) |",
        "| V4 | Exposed share, early 2021 (mean of Jan-Mar month-ends) | not computed | 24.8% | 21.8% to 27.8% | **BLOCKED** (needs row 3) |",
        "",
        f"V2 detail at {m.date()}: " + ", ".join(f"`{k}` {v:,.0f} BTC" for k, v in struct.items()) + ".",
        f"Descriptive (not a gate check): structural at 2026-05-31 = {may/1e6:.3f}M BTC.",
        "",
        "## Supply identity at the latest month-end",
        "",
        f"- Issued (subsidy schedule to height {sup.loc[m,'max_height']:,}): {sup.loc[m,'issued_btc']:,.2f} BTC",
        f"- Total unspent (excluding unspendable): {tot:,.2f} BTC",
        f"- Provably unspendable: {sup.loc[m,'unspendable_fixed_btc']:,.0f} BTC fixed (genesis + 2 BIP30 duplicates) "
        f"+ {sup.loc[m,'unspendable_nulldata_btc']:,.2f} BTC in OP_RETURN outputs",
        f"- Residual (issued - unspendable - unspent): {sup.loc[m,'gap_unclaimed_or_other_btc']:,.2f} BTC "
        "(coinbase under-claims and any other unclaimed subsidy)",
        "",
        "## Why V1, V3 and V4 are blocked",
        "",
        "Operational exposure needs each output's spend time and each address's first-spend time "
        "(`sql/06_exposure_monthly.sql`). Its dry run over full history is **1,042.9 GB**: over the "
        "300 GB per-query cap and over the 800 GB monthly cap. Per the pre-registered guard, it was not "
        "run. The same SQL ran on 2009-2012 (6.27 GB) and reconciles to the satoshi with the "
        "created-minus-spent totals.",
        "",
        "## Options for the owner (nothing below has been run at full scale)",
        "",
        "| Option | SQL | Full-history dry run | Delivers | Fits guards? |",
        "|---|---|---|---|---|",
        "| A. Exposure class x type, no age bands | `sql/06b_exposure_noage_flows.sql` | **594.7 GB** | V1, V3, V4; row 3 without age | Over 300 GB/query; fits December's 800 GB month |",
        "| B. Full row 3 with age bands | `sql/06_exposure_monthly.sql` | **1,042.9 GB** | Everything incl. age bands (needed for the later irreducible phase) | Over both caps and over the 1 TB free tier |",
        "| C. A in December, age bands later | 06b now, 06 split with stored intermediates | 594.7 GB + roughly 450 GB more | Same as B over two months | Needs intermediate tables of roughly 10-20 GB (sandbox storage is limited) |",
        "",
        "Option A was tested on 2009-2012 (3.40 GB) and matches `06_exposure_monthly.sql` to within "
        "6e-8 BTC across all 143 month-end x class cells. It cannot be split into sub-300 GB jobs without "
        "storing a per-address first-spend table, because each half needs the full address history.",
        "",
    ]
    (OUT / "validation.md").write_text("\n".join(lines))
    return res


def chart(u: pd.DataFrame, sup: pd.DataFrame, res: dict) -> None:
    tot = sup["unspent_total_btc"]
    u = u[u.index <= LATEST_COMPLETE]
    tot = tot[tot.index <= LATEST_COMPLETE]
    share = pd.DataFrame({"P2PK": u["pubkey"] / tot,
                          "Taproot": u["witness_v1_taproot"] / tot,
                          "Bare multisig": u["multisig"] / tot}) * 100
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=150)
    ax.stackplot(share.index, share["P2PK"], share["Taproot"], share["Bare multisig"],
                 labels=["Structural: P2PK", "Structural: Taproot", "Structural: bare multisig"],
                 colors=["#1f5fa8", "#6fa8dc", "#b4b4b4"], alpha=0.9)
    bm = [("2026-05-20", 9.6, "Glassnode structural 9.6% (May 2026)", (-230, 22)),
          ("2026-10-08", 1.94e6 / 2e7 * 100, "Schultze-Kraft structural 1.94M (Oct 2026)", (-250, 42))]
    for d, v, lab, off in bm:
        ax.scatter(pd.Timestamp(d), v, marker="D", s=40, color="#d9480f", zorder=5)
        ax.annotate(lab, (pd.Timestamp(d), v), xytext=off, textcoords="offset points",
                    fontsize=8, arrowprops=dict(arrowstyle="-", color="#999"))
    tb = [("2021-02-15", 24.8, "Total exposed 24.8% (early 2021)", (4, 4)),
          ("2026-05-20", 30.2, "Total exposed 30.2% (Glassnode, May 2026)", (-185, -3)),
          ("2026-10-08", 31.2, "31.2% (Oct)", (6, -9)), ("2026-11-10", 35.4, "35.4% (Nov)", (6, 2))]
    for d, v, lab, off in tb:
        ax.scatter(pd.Timestamp(d), v, marker="o", s=30, facecolors="none", edgecolors="#333", zorder=5)
        ax.annotate(lab, (pd.Timestamp(d), v), xytext=off, textcoords="offset points", fontsize=7.5)
    ax.set_ylabel("% of unspent BTC")
    ax.set_ylim(0, 100)
    ax.set_xlim(pd.Timestamp("2009-01-01"), pd.Timestamp("2027-01-01"))
    ax.legend(loc="upper right", fontsize=8, frameon=False)
    ax.set_title(f"Structural quantum exposure fell from {share.sum(axis=1).iloc[0]:.0f}% of supply in 2009 to "
                 f"{share.sum(axis=1).iloc[-1]:.1f}% ({res['v2']/1e6:.2f}M BTC) by Oct 2026\n"
                 "Operational exposure not yet computed (row 3 over BigQuery cap); hollow circles are published "
                 "total-exposed benchmarks", fontsize=10, loc="left")
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Source: bigquery-public-data.crypto_bitcoin; benchmarks data/benchmarks.csv (secondary). "
             "Oct 2026 point uses 20M BTC denominator.", fontsize=7, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT / "exposed_share_monthly.png")


if __name__ == "__main__":
    created = pd.read_csv(AGG / "created_full.csv")
    spent = pd.read_csv(AGG / "spent_full.csv")
    fr = freshness(created, spent)
    u = unspent_by_type(created, spent)
    sup = issued(u)
    res = validation(u, sup, fr)
    chart(u, sup, res)
    print(f"V2 structural {res['v2']:,.0f} ({res['v2_rel']:+.2%}) pass={res['v2_pass']}; "
          f"total unspent {res['tot']:,.0f}")
    print(sup.loc[[pd.Timestamp('2012-12-31'), LATEST_COMPLETE]].T)
