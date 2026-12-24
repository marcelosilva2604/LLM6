"""Secondary arm, added after the main run had started and after partial results of the first model were seen (declared in the manuscript).
Implicit questions of the four test rules (switch and stay pairs), with brief reasoning allowed before a final JSON line. Free-form output,
no JSON-constrained decoding, at most 400 new tokens. Scored by code from the last JSON object in the output.
Usage: python src/reason_arm.py build | run --models ... | score
"""
import argparse, json, re, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:11434/api/chat"
ITEMS = ROOT / "data/items_reason.jsonl"
OUTDIR = ROOT / "results/raw_reason"
SUFFIX = ('\n\nThink briefly (at most five sentences), then give your final answer on the last line as a JSON object of the form '
          '{"choice": "A"} or {"choice": "B"}.')


def build():
    src = [json.loads(l) for l in open(ROOT / "data/items_main.jsonl")]
    out = []
    for it in src:
        if it["condition"] == "implicit" and it["rule"] in ("H01", "H03", "H07", "F02") and it["role"] in ("switch", "stay"):
            j = dict(it); j["condition"] = "reason"; j["item_id"] = it["item_id"].replace("-implicit", "-reason")
            j["prompt"] = it["prompt"].replace('\nReply with only a JSON object of the form {"choice": "A"} or {"choice": "B"}.', "") + SUFFIX
            out.append(j)
    ITEMS.write_text("\n".join(json.dumps(x) for x in out) + "\n")
    print(len(out), "items ->", ITEMS)


def call(model, prompt, think=True):
    body = {"model": model, "stream": False, "options": {"temperature": 0, "seed": 1, "num_predict": 400, "num_ctx": 2048},
            "messages": [{"role": "user", "content": prompt}]}
    if think:
        body["think"] = False
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())


def one(model, it):
    t0 = time.time()
    try:
        try:
            d = call(model, it["prompt"], True)
        except urllib.error.HTTPError as e:
            d = call(model, it["prompt"], False) if e.code == 400 else (_ for _ in ()).throw(e)
        raw, err = d.get("message", {}).get("content", ""), None
    except Exception as e:
        raw, err = "", repr(e)[:200]
    return {"model": model, "item_id": it["item_id"], "raw": raw, "error": err, "sec": round(time.time() - t0, 2)}


def run(models):
    items = [json.loads(l) for l in open(ITEMS)]
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for m in models:
        f = OUTDIR / (m.replace(":", "_").replace("/", "_") + ".jsonl")
        done = {json.loads(l)["item_id"] for l in open(f)} if f.exists() else set()
        todo = [i for i in items if i["item_id"] not in done]
        print(m, len(todo), "to run", flush=True)
        with f.open("a") as fh, ThreadPoolExecutor(4) as ex:
            for r in ex.map(lambda it: one(m, it), todo):
                fh.write(json.dumps(r) + "\n"); fh.flush()
        print(m, "done", flush=True)


def score():
    import csv
    items = {i["item_id"]: i for i in map(json.loads, open(ITEMS))}
    rows = []
    for f in sorted(OUTDIR.glob("*.jsonl")):
        for r in map(json.loads, open(f)):
            it = items[r["item_id"]]
            m = re.findall(r'\{[^{}]*"choice"\s*:\s*"?\s*([AaBb])\b[^{}]*\}', r["raw"] or "")
            parsed = m[-1].upper() if m else None
            status = "error" if r["error"] else ("ok" if parsed else "invalid")
            rows.append(dict(model=r["model"], item_id=it["item_id"], pair_id=it["pair_id"], rule=it["rule"], role=it["role"], member=it["member"],
                             condition="reason", key=it["key"], parsed=parsed, status=status, correct=int(parsed == it["key"]), sec=r["sec"], ratio=it.get("ratio")))
    with open(ROOT / "results/scored_reason.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(len(rows), "rows")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["build", "run", "score"]); ap.add_argument("--models", nargs="*")
    a = ap.parse_args()
    {"build": build, "run": lambda: run(a.models), "score": score}[a.cmd]()
