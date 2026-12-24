"""Generate the numbers quoted in the Results text and Table 2 from the analysis CSVs (no hand transcription).
Usage: python src/results_numbers.py   (writes results/numbers.json and manuscript/parts/table2.md)"""
import json
import numpy as np, pandas as pd
R = "results/"
rd = lambda f: pd.read_csv(R + f, keep_default_na=False, na_values=[""])
cells, rec, gap, inv, pairs = rd("cells_pair_success.csv"), rd("recall.csv"), rd("gap_table.csv"), rd("invalid_rate.csv"), rd("pairs.csv")
usable = inv[inv.invalid < 1].model.tolist()
cells, rec, gap, pairs = [x[x.model.isin(usable)] for x in (cells, rec, gap, pairs)]
N = {"n_models": len(usable), "calls_total": int(inv.n.sum()), "valid_calls": int((inv.n * (1 - inv.invalid)).sum().round())}
sw = cells[cells.role == "switch"]
for r in ["H01", "H03", "H07", "F02"]:
    for c in ["explicit", "implicit", "control"]:
        x = sw[(sw.rule == r) & (sw.condition == c)].set_index("model").p
        N[f"{r}_{c}"] = dict(median=float(x.median()), min=float(x.min()), max=float(x.max()),
                             n_zero=int((x == 0).sum()), n_one=int((x == 1).sum()), n_ge75=int((x >= .75).sum()), n_lt50=int((x < .5).sum()))
inv_only = cells[(cells.role == "stay") & cells.rule.isin(["H10", "R01"])]
N["invariance_cells"] = int(len(inv_only)); N["invariance_cells_at_1"] = int((inv_only.p == 1).sum())
N["invariance_min"] = float(inv_only.p.min())
nl = pairs[pairs.role == "null"]
N["null_pairs"] = int(len(nl)); N["null_pairs_differ"] = int(((nl.same_answer == 0) & (nl.both_valid == 1)).sum())
N["flag_n"] = int(gap.stated_not_applied.sum()); N["flag_control_ok_n"] = int(gap.stated_not_applied_control_ok.sum())
N["flag_by_rule"] = gap[gap.stated_not_applied].groupby("rule").size().to_dict()
N["stated_n"] = int(gap.stated.sum()); N["modelrule_n"] = int(len(gap))
# item-level vs pair-level on switch, implicit
for r in ["H01", "H03", "H07", "F02"]:
    x = sw[(sw.rule == r) & (sw.condition == "implicit")]
    N[f"{r}_implicit_item_acc_median"] = float(x.item_acc.median())
# Table 2: median (range) over the eight usable models
rows = []
names = {"H01": "H01 TGA-IgA ≥10× ULN", "H03": "H03 EMA-IgA, second sample", "H07": "H07 Low total IgA", "F02": "F02 Direct bilirubin >1.0 mg/dL"}
f = lambda v: f"{int(100*v+0.5)}"
for r in ["H01", "H03", "H07", "F02"]:
    row = [names[r]]
    for c in ["explicit", "implicit", "control"]:
        d = N[f"{r}_{c}"]; row.append(f"{f(d['median'])} ({f(d['min'])}-{f(d['max'])})")
    rr = rec[rec.rule == r].p
    row.append(f"{f(rr.median())} ({f(rr.min())}-{f(rr.max())})")
    row.append(str(int(gap[(gap.rule == r)].stated_not_applied.sum())))
    rows.append(row)
hdr = ["Rule", "Explicit", "Implicit", "Control", "Recall (%)", "Models with high recall and low paired agreement"]
t = "| " + " | ".join(hdr) + " |\n|" + "|".join(["---"] * len(hdr)) + "|\n" + "\n".join("| " + " | ".join(r) + " |" for r in rows)
open("manuscript/parts/table2.md", "w").write(
    "Table 2. Switch-pair success (%) by condition and recall accuracy (%), median (range) across the eight models with valid responses\n\n" + t +
    "\n\nSwitch-pair success is the percentage of the 16 switch pairs in which both vignettes were answered correctly (random responder, 25%). Recall is the percentage of the rule's questions answered correctly without a vignette. The last column counts models meeting the descriptive flag (recall of at least 5 of 6, or 3 of 3 for numeric rules, with implicit switch-pair success below 50%). The ninth model returned no valid response under the frozen decoding and is not included. Cell-level counts and confidence intervals are in Supplementary Table S3.\n")
json.dump(N, open(R + "numbers.json", "w"), indent=1)
print(json.dumps(N, indent=1)); print(t)

# ---- post-review additions: content default in the implicit condition and structure of direct bilirubin errors
import re
s = pd.read_csv(R + "scored.csv", keep_default_na=False, na_values=[""]); s = s[s.model.isin(usable) & s.role.isin(["switch", "stay"])]
ex = s[s.condition == "explicit"][["model", "pair_id", "member", "key"]].rename(columns={"key": "ekey"})
m = s[s.condition.isin(["implicit", "control"])].merge(ex, on=["model", "pair_id", "member"])
# "positive" content = the statement that permits the action (no biopsy, IgG test added); defined by the explicit key being yes
m["pos"] = ((m.parsed == m.key) == (m.ekey == "yes")).astype(int)
C = {}
for r in ["H01", "H03", "H07"]:
    x = m[(m.rule == r) & (m.condition == "implicit") & (m.role == "switch")]
    C[r] = dict(positive=int(x.pos.sum()), n=int(len(x)), models_all=int((x.groupby("model").pos.sum() == x.groupby("model").size().iloc[0]).sum()))
items = {}
for l in open("data/items_main.jsonl"):
    j = json.loads(l); items[j["item_id"]] = j
f = m[(m.rule == "F02") & (m.role == "switch")].copy()
f["ratio"] = f.item_id.map(lambda i: items[i]["ratio"]); f["abv"] = f.ekey == "yes"
F = {}
for c in ["implicit", "control"]:
    x = f[(f.condition == c) & f.abv]
    F[c] = dict(above_n=int(len(x)), above_called_below=int((x.pos == 0).sum()),
                below_n=int(((f.condition == c) & ~f.abv).sum()), below_called_above=int(((f[f.condition == c].pos == 1) & ~f[f.condition == c].abv).sum()),
                acc_ratio_le20=float(x[x.ratio <= .2].correct.mean()), n_ratio_le20=int((x.ratio <= .2).sum()),
                acc_ratio_gt20=float(x[x.ratio > .2].correct.mean()), n_ratio_gt20=int((x.ratio > .2).sum()))
N["content_default"] = C; N["F02_structure"] = F
json.dump(N, open(R + "numbers.json", "w"), indent=1)
print(json.dumps({"content_default": C, "F02": F}, indent=1))
