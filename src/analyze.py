"""Descriptive analysis of scored outputs. Unit of analysis: matched pair within rule and model.
Pair success = both members answered correctly. Exact (Clopper-Pearson) 95% CI. No inference across rules or models.
Usage: python src/analyze.py --scored results/scored.csv --out results
"""
import argparse, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import beta

TEST_RULES = ["H01", "H03", "H07", "F02"]
DEV_RULES = ["H10", "R01"]
ORDER = ["H01", "H03", "H07", "F02", "H10", "R01"]


def cp(k, n, a=0.05):
    if n == 0:
        return (np.nan, np.nan)
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return (lo, hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scored", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    d = pd.read_csv(a.scored, keep_default_na=False, na_values=[""]).drop_duplicates(["model", "item_id"], keep="first")
    d["ok"] = (d.status == "ok").astype(int)

    # ---- pair table (non-recall)
    v = d[d.condition != "recall"]
    pa = v.pivot_table(index=["model", "rule", "role", "condition", "pair_id"], columns="member",
                       values=["correct", "parsed", "ok"], aggfunc="first")
    pa.columns = [f"{x}_{y}" for x, y in pa.columns]
    pa = pa.reset_index()
    pa["success"] = ((pa.correct_a == 1) & (pa.correct_b == 1)).astype(int)
    valid = (pa.ok_a == 1) & (pa.ok_b == 1)
    pa["same_answer"] = ((pa.parsed_a.astype(str) == pa.parsed_b.astype(str)) & valid).astype(int)
    pa["both_valid"] = valid.astype(int)
    pa.to_csv(out / "pairs.csv", index=False)

    rows = []
    for (m, r, ro, c), g in pa.groupby(["model", "rule", "role", "condition"]):
        k, n = int(g.success.sum()), len(g)
        lo, hi = cp(k, n)
        rows.append(dict(model=m, rule=r, role=ro, condition=c, n_pairs=n, k=k, p=k / n, lo=lo, hi=hi,
                         item_acc=(g.correct_a.sum() + g.correct_b.sum()) / (2 * n),
                         same_answer=(g.same_answer.sum() / g.both_valid.sum()) if g.both_valid.sum() else np.nan))
    cells = pd.DataFrame(rows)
    cells.to_csv(out / "cells_pair_success.csv", index=False)

    # ---- completeness against the frozen manifest
    exp = d.groupby("model").size()
    pd.DataFrame({"model": exp.index, "rows": exp.values, "expected": 1278, "missing": 1278 - exp.values}).to_csv(out / "completeness.csv", index=False)

    # ---- recall
    rc = d[d.condition == "recall"].groupby(["model", "rule"]).agg(n=("correct", "size"), k=("correct", "sum")).reset_index()
    rc["p"] = rc.k / rc.n
    if len(rc):
        rc[["lo", "hi"]] = rc.apply(lambda r: pd.Series(cp(int(r.k), int(r.n))), axis=1)
    else:
        rc["lo"] = rc["hi"] = []
    rc.to_csv(out / "recall.csv", index=False)

    # ---- format failures and position bias
    inv = d.groupby("model").agg(n=("ok", "size"), invalid=("ok", lambda s: 1 - s.mean())).reset_index()
    inv.to_csv(out / "invalid_rate.csv", index=False)
    im = d[(d.condition == "implicit") & (d.ok == 1)]
    pos = im.groupby(["model", "rule"]).agg(n=("parsed", "size"), pA=("parsed", lambda s: (s == "A").mean())).reset_index()
    pos.to_csv(out / "position_bias.csv", index=False)

    # ---- panel summary across the nine models (descriptive only)
    # models with no valid response (invalid rate 1.0) are excluded from the descriptive panel summary
    usable = inv[inv.invalid < 1].model
    pan = cells[cells.model.isin(usable)].groupby(["rule", "role", "condition"]).p.agg(["median", "min", "max", "count"]).reset_index()
    pan.to_csv(out / "panel_summary.csv", index=False)

    # ---- stated vs applied (switch rules): recall accuracy and implicit/explicit/control switch-pair success
    sw = cells[cells.role == "switch"].pivot_table(index=["model", "rule"], columns="condition", values="p").reset_index()
    gap = sw.merge(rc[["model", "rule", "p"]].rename(columns={"p": "recall"}), on=["model", "rule"], how="left")
    gap["stated"] = gap.recall >= 0.83
    gap["stated_not_applied"] = gap.stated & (gap.implicit < 0.5)
    gap["stated_not_applied_control_ok"] = gap.stated_not_applied & (gap.control >= 0.75)  # added after partial results were seen
    gap.to_csv(out / "gap_table.csv", index=False)
    print(cells[cells.role == "switch"].pivot_table(index="model", columns=["rule", "condition"], values="p").round(2).to_string())
    print(inv.round(3).to_string())


if __name__ == "__main__":
    main()
