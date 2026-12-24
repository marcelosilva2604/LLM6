"""Descriptive analysis of the post hoc prompt-structure arm (docs/POSTHOC_ARM_SPEC.md).
Usage: python src/score.py --items data/items_posthoc.jsonl --raw results/raw_posthoc --out results/scored_posthoc.csv
       python src/analyze_posthoc.py
Writes results/posthoc_cells.csv: successful switch pairs per model, rule, and cell, with main-run explicit and implicit cells alongside.
"""
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import beta

ROOT = Path(__file__).resolve().parents[1]


def cp(k, n, a=0.05):
    lo = 0.0 if k == 0 else beta.ppf(a / 2, k, n - k + 1)
    hi = 1.0 if k == n else beta.ppf(1 - a / 2, k + 1, n - k)
    return lo, hi


d = pd.read_csv(ROOT / "results/scored_posthoc.csv", keep_default_na=False, na_values=[""])
items = pd.read_json(ROOT / "data/items_posthoc.jsonl", lines=True)[["item_id", "cell"]]
d = d.merge(items, on="item_id")
pa = d.pivot_table(index=["model", "rule", "cell", "pair_id"], columns="member", values="correct", aggfunc="first").reset_index()
pa["success"] = ((pa.a == 1) & (pa.b == 1)).astype(int)
g = pa.groupby(["model", "rule", "cell"]).success.agg(["sum", "count"]).reset_index().rename(columns={"sum": "k", "count": "n_pairs"})
main = pd.read_csv(ROOT / "results/cells_pair_success.csv", keep_default_na=False, na_values=[""])
main = main[(main.role == "switch") & main.condition.isin(["explicit", "implicit"]) & main.rule.isin(["H01", "H03", "H07", "F02"])]
main = main.assign(cell=main.condition.map({"explicit": "main_explicit", "implicit": "main_implicit"}))[["model", "rule", "cell", "k", "n_pairs"]]
out = pd.concat([g, main], ignore_index=True)
out = out[out.model.isin(g.model.unique())]
out["p"] = out.k / out.n_pairs
out[["lo", "hi"]] = [cp(int(k), int(n)) for k, n in zip(out.k, out.n_pairs)]
invalid = d.assign(bad=(d.status != "ok").astype(int)).groupby("cell").bad.agg(["sum", "count"])
out.to_csv(ROOT / "results/posthoc_cells.csv", index=False)
print(invalid)
tab = out.pivot_table(index=["rule", "model"], columns="cell", values="k", aggfunc="first")
print(tab.to_string())
print(out.groupby(["rule", "cell"]).k.median().unstack().to_string())
