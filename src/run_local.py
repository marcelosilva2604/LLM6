"""Run items against local Ollama models. Deterministic decoding, independent calls, resume-safe.
Usage: python src/run_local.py --items data/items_main.jsonl data/items_main_recall.jsonl --models gemma3:27b --out results/raw
"""
import argparse, hashlib, json, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

URL = "http://127.0.0.1:11434/api/chat"
SEED = 1
OPTIONS = {"temperature": 0, "seed": SEED, "num_predict": 64, "num_ctx": 2048}


def call(model, prompt, think_param=True):
    body = {"model": model, "stream": False, "format": "json", "options": OPTIONS,
            "messages": [{"role": "user", "content": prompt}]}
    if think_param:
        body["think"] = False
    req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.loads(r.read())


def one(model, it):
    t0 = time.time()
    try:
        try:
            d = call(model, it["prompt"], True)
        except urllib.error.HTTPError as e:
            if e.code == 400:
                d = call(model, it["prompt"], False)
            else:
                raise
        raw = d.get("message", {}).get("content", "")
        err = None
    except Exception as e:  # recorded, scored as failure, never retried silently
        raw, err = "", repr(e)[:200]
    return {"model": model, "item_id": it["item_id"], "raw": raw, "error": err, "sec": round(time.time() - t0, 2),
            "prompt_sha": hashlib.sha256(it["prompt"].encode()).hexdigest()[:12]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--models", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    items = [json.loads(l) for p in a.items for l in open(p)]
    if a.limit:
        items = items[:a.limit]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for model in a.models:
        f = out / (model.replace(":", "_").replace("/", "_") + ".jsonl")
        done = {json.loads(l)["item_id"] for l in open(f)} if f.exists() else set()
        todo = [it for it in items if it["item_id"] not in done]
        print(f"{model}: {len(todo)} to run ({len(done)} done)", flush=True)
        t0 = time.time()
        with f.open("a") as fh, ThreadPoolExecutor(a.workers) as ex:
            for n, r in enumerate(ex.map(lambda it: one(model, it), todo), 1):
                fh.write(json.dumps(r) + "\n"); fh.flush()
                if n % 100 == 0:
                    print(f"  {model} {n}/{len(todo)} {time.time()-t0:.0f}s", flush=True)
        print(f"{model} finished in {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
