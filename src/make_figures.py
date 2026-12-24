"""Figures for the manuscript from results/cells_pair_success.csv, results/recall.csv. Static images, one mode (light)."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

R = Path(sys.argv[1] if len(sys.argv) > 1 else "results")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "manuscript/figures"); OUT.mkdir(parents=True, exist_ok=True)
TEXT, SUB, GRID, BLUE = "#191919", "#666666", "#e6e6e6", "#257de0"
RULES = ["H01", "H03", "H07", "F02"]
RULE_LABEL = {"H01": "H01\nTGA-IgA ≥10× ULN", "H03": "H03\nEMA-IgA, 2nd sample", "H07": "H07\nLow total IgA", "F02": "F02\nDirect bilirubin >1.0"}
COND = [("explicit", "Explicit (guideline named)"), ("implicit", "Implicit (management question)"), ("control", "Control (rule supplied)")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": TEXT, "axes.edgecolor": SUB})

cells = pd.read_csv(R / "cells_pair_success.csv", keep_default_na=False)
cells = cells[~cells.model.str.startswith("olmo")]  # no valid response under the frozen decoding; see text
rec = pd.read_csv(R / "recall.csv")
rec = rec[~rec.model.str.startswith("olmo")]
sw = cells[(cells.role == "switch") & (cells.rule.isin(RULES))]
models = sorted(sw.model.unique(), key=lambda m: -sw[(sw.model == m) & (sw.condition == "implicit")].p.mean())
short = lambda m: m.split(":")[0]
cmap = LinearSegmentedColormap.from_list("seq", ["#f1f6fd", "#9cc3f0", "#257de0", "#0b3a73"])

# ---- Figure 1: switch-pair success heatmap, rule x model, three conditions
fig, axes = plt.subplots(1, 3, figsize=(7.2, 0.33 * len(models) + 1.7), sharey=True)
for ax, (c, title) in zip(axes, COND):
    M = sw[sw.condition == c].pivot(index="model", columns="rule", values="p").reindex(index=models, columns=RULES)
    im = ax.imshow(M.values, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    ax.set_xticks(range(len(RULES))); ax.set_xticklabels(RULES, fontsize=7)
    ax.xaxis.tick_top(); ax.set_title(title, fontsize=8, pad=34, color=TEXT)
    ax.set_yticks(range(len(models))); ax.set_yticklabels([short(m) for m in models], fontsize=7)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M.values[i, j]
            if not np.isnan(v):
                ax.text(j, i, f"{int(100*v+0.5)}", ha="center", va="center", fontsize=7, color="white" if v > 0.55 else TEXT)
    for s in ax.spines.values(): s.set_visible(False)
    ax.set_xticks(np.arange(-.5, len(RULES), 1), minor=True); ax.set_yticks(np.arange(-.5, len(models), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.5); ax.tick_params(which="both", length=0)
fig.text(0.01, 0.01, "Cell value: % of the 16 switch pairs in which both vignettes were answered correctly (chance for a random responder: 25%).", fontsize=6.5, color=SUB)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT / "figure1_switch_heatmap.png", dpi=1200); fig.savefig(OUT / "figure1_switch_heatmap.pdf"); plt.close(fig)

# ---- Figure 2: stated vs applied, paired dots per model within rule
fig, axes = plt.subplots(1, 4, figsize=(7.2, 0.28 * len(models) + 1.4), sharey=True)
for ax, r in zip(axes, RULES):
    for i, m in enumerate(models):
        rr = rec[(rec.model == m) & (rec.rule == r)]
        ap = sw[(sw.model == m) & (sw.rule == r) & (sw.condition == "implicit")]
        if len(rr) and len(ap):
            x1, x2 = float(rr.p.iloc[0]), float(ap.p.iloc[0])
            ax.plot([x1, x2], [i, i], color=GRID, lw=2, zorder=1)
            ax.scatter([x1], [i], s=26, facecolor="white", edgecolor=SUB, linewidth=1.2, zorder=2)
            ax.scatter([x2], [i], s=26, color=BLUE, zorder=3)
    ax.axvline(0.25, color=GRID, lw=1, ls=(0, (3, 3)), zorder=0)
    ax.set_xlim(-0.04, 1.04); ax.set_ylim(len(models) - .5, -.5)
    ax.set_xticks([0, .5, 1]); ax.set_xticklabels(["0", "50", "100"])
    ax.set_title(RULE_LABEL[r], fontsize=6.8); ax.grid(axis="x", color=GRID, lw=.6); ax.set_axisbelow(True)
    for s in ["top", "right", "left"]: ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
axes[0].set_yticks(range(len(models))); axes[0].set_yticklabels([short(m) for m in models], fontsize=7)
fig.text(0.5, 0.01, "%  (open circle: recall questions answered correctly; blue: implicit switch pairs with both vignettes correct; dashed line: chance for pairs, 25%)",
         ha="center", fontsize=6.5, color=SUB)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(OUT / "figure2_stated_vs_applied.png", dpi=1200); fig.savefig(OUT / "figure2_stated_vs_applied.pdf"); plt.close(fig)
print("figures written to", OUT)
