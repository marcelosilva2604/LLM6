"""Secondary arm (brief reasoning): pair success by model, rule and pair type for the implicit question, with exact 95% CI.
Usage: python src/analyze_reason.py   (reads results/scored_reason.csv, writes results/reason_cells.csv)"""
import numpy as np, pandas as pd
from scipy.stats import beta
d = pd.read_csv("results/scored_reason.csv", keep_default_na=False, na_values=[""])
imp = pd.read_csv("results/scored.csv", keep_default_na=False, na_values=[""])
imp = imp[(imp.condition == "implicit") & imp.model.isin(d.model.unique()) & imp.rule.isin(["H01", "H03", "H07", "F02"]) & imp.role.isin(["switch", "stay"])]

def pairs(x):
    p = x.pivot_table(index=["model", "rule", "role", "pair_id"], columns="member", values="correct", aggfunc="first").reset_index()
    p["success"] = ((p.a == 1) & (p.b == 1)).astype(int); return p
def cp(k, n):
    return (0.0 if k == 0 else beta.ppf(.025, k, n - k + 1), 1.0 if k == n else beta.ppf(.975, k + 1, n - k))
rows = []
for name, x in (("reasoning", d), ("direct (main run)", imp)):
    p = pairs(x)
    for (m, r, ro), g in p.groupby(["model", "rule", "role"]):
        k, n = int(g.success.sum()), len(g); lo, hi = cp(k, n)
        rows.append(dict(arm=name, model=m, rule=r, role=ro, n_pairs=n, k=k, p=k / n, lo=lo, hi=hi))
out = pd.DataFrame(rows); out.to_csv("results/reason_cells.csv", index=False)
inv = d.groupby("model").agg(n=("status", "size"), unparsed=("status", lambda s: (s != "ok").mean())).reset_index()
inv.to_csv("results/reason_invalid.csv", index=False)
pd.set_option("display.width", 200)
print(out[out.role == "switch"].pivot_table(index=["model", "rule"], columns="arm", values="p").round(2)); print(inv)
