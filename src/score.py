"""Score raw model outputs against answer keys. No manual scoring and no model judge.
Usage: python src/score.py --items data/items_main.jsonl data/items_main_recall.jsonl --raw results/raw --out results/scored.csv
"""
import argparse, csv, json, re
from pathlib import Path


def parse(raw, item):
    """Return (parsed_value, status). status: ok | invalid. Unparsable output counts as a failure."""
    try:
        d = json.loads(raw)
    except Exception:
        m = re.search(r"\{.*?\}", raw or "", re.S)
        try:
            d = json.loads(m.group(0)) if m else None
        except Exception:
            d = None
    if not isinstance(d, dict):
        return None, "invalid"
    cond, kind = item["condition"], item.get("kind")
    if cond == "recall" and kind == "num":
        for v in d.values():
            try:
                return float(str(v).strip().split()[0]), "ok"
            except Exception:
                continue
        return None, "invalid"
    if cond in ("implicit", "control"):
        v = str(d.get("choice", "")).strip().upper()[:1]
        return (v, "ok") if v in ("A", "B") else (None, "invalid")
    v = str(d.get("answer", "")).strip().lower()
    return (v, "ok") if v in ("yes", "no") else (None, "invalid")


def correct(parsed, item):
    if parsed is None:
        return 0
    if item["condition"] == "recall" and item.get("kind") == "num":
        return int(abs(parsed - float(item["key"])) < 1e-9)
    return int(parsed == item["key"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    items = {it["item_id"]: it for p in a.items for it in map(json.loads, open(p))}
    rows = []
    for f in sorted(Path(a.raw).glob("*.jsonl")):
        for r in map(json.loads, open(f)):
            it = items.get(r["item_id"])
            if it is None:
                continue
            parsed, status = parse(r["raw"], it)
            if r["error"]:
                status = "error"
            rows.append(dict(model=r["model"], item_id=it["item_id"], pair_id=it["pair_id"], rule=it["rule"], role=it["role"],
                             member=it["member"], condition=it["condition"], key=it["key"], parsed=parsed, status=status,
                             correct=correct(parsed, it), sec=r["sec"], ratio=it.get("ratio")))
    with open(a.out, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(len(rows), "rows ->", a.out)


if __name__ == "__main__":
    main()
