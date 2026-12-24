"""Post hoc sensitivity for the hosted-model arm: responses not in the exact requested form and the effect of strict scoring (same definition as src/strict_audit.py)."""
import json, re, sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
items = {i["item_id"]: i for p in ("data/items_main.jsonl", "data/items_main_recall.jsonl") for i in map(json.loads, open(ROOT / p))}


def strict_ok(raw, it):
    try:
        d = json.loads(raw)
    except Exception:
        return None
    if not isinstance(d, dict) or len(d) != 1:
        return None
    (k, v), = d.items()
    c = it["condition"]
    if c in ("implicit", "control"):
        return v if (k == "choice" and v in ("A", "B")) else None
    if c == "explicit" or it.get("kind") == "yn":
        return v if (k == "answer" and v in ("yes", "no")) else None
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


rows = []
for f in sorted((ROOT / "results/raw_api").glob("*.jsonl")):
    for r in map(json.loads, open(f)):
        it = items[r["item_id"]]
        v = strict_ok(r["raw"], it)
        if it["condition"] == "recall" and it.get("kind") == "num":
            corr = int(v is not None and abs(float(v) - float(it["key"])) < 1e-9)
        else:
            corr = int(v == it["key"])
        rows.append(dict(model=r["model"], item_id=r["item_id"], pair_id=it["pair_id"], rule=it["rule"], role=it["role"], member=it["member"],
                         condition=it["condition"], strict_form=int(v is not None), strict_correct=corr))
d = pd.DataFrame(rows)
d.to_csv(ROOT / "results/strict_scored_api.csv", index=False)
print(d.groupby("model").strict_form.mean().round(4).to_string())
