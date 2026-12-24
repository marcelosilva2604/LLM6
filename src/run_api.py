"""Run items against hosted models (Anthropic and OpenAI APIs). Post hoc arm, see docs/API_ARM_SPEC.md.
Keys are read from an .env file passed with --env (values are never printed). Resume-safe, independent calls.
Usage: python src/run_api.py --provider anthropic --model claude-sonnet-5-6 --items data/items_main.jsonl data/items_main_recall.jsonl --out results/raw_api --env <path to .env>
"""
import argparse, hashlib, json, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from dotenv import dotenv_values

MAXTOK = 1024


def make_caller(provider, key):
    if provider == "anthropic":
        import anthropic
        c = anthropic.Anthropic(api_key=key, max_retries=4)
        def call(model, prompt, drop):
            kw = dict(model=model, max_tokens=MAXTOK, messages=[{"role": "user", "content": prompt}])
            if "effort" not in drop:
                kw["output_config"] = {"effort": "low"}
            r = c.messages.create(**kw)
            txt = "".join(b.text for b in r.content if getattr(b, "type", "") == "text")
            return txt, dict(stop=r.stop_reason, inp=r.usage.input_tokens, out=r.usage.output_tokens)
        return call
    import openai
    c = openai.OpenAI(api_key=key, max_retries=4)
    def call(model, prompt, drop):
        kw = dict(model=model, max_completion_tokens=MAXTOK, messages=[{"role": "user", "content": prompt}])
        if "effort" not in drop: kw["reasoning_effort"] = "low"
        if "json" not in drop: kw["response_format"] = {"type": "json_object"}
        r = c.chat.completions.create(**kw)
        ch = r.choices[0]
        return ch.message.content or "", dict(stop=ch.finish_reason, inp=r.usage.prompt_tokens, out=r.usage.completion_tokens)
    return call


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--provider", required=True, choices=["anthropic", "openai"]); ap.add_argument("--model", required=True)
    ap.add_argument("--items", nargs="+", required=True); ap.add_argument("--out", required=True); ap.add_argument("--env", required=True)
    ap.add_argument("--workers", type=int, default=8); ap.add_argument("--limit", type=int, default=0)
    a = ap.parse_args()
    key = dotenv_values(a.env)["ANTHROPIC_API_KEY" if a.provider == "anthropic" else "OPENAI_API_KEY"]
    call = make_caller(a.provider, key)
    items = [json.loads(l) for p in a.items for l in open(p)]
    if a.limit: items = items[:a.limit]
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    f = out / (a.model.replace("/", "_") + ".jsonl")
    done = {json.loads(l)["item_id"] for l in open(f)} if f.exists() else set()
    todo = [it for it in items if it["item_id"] not in done]
    print(f"{a.model}: {len(todo)} to run ({len(done)} done)", flush=True)
    dropped = set()

    def one(it):
        t0 = time.time(); raw, err, meta = "", None, {}
        for attempt in range(6):
            try:
                raw, meta = call(a.model, it["prompt"], dropped); err = None; break
            except Exception as e:
                msg = repr(e)[:300]; err = msg
                st = getattr(e, "status_code", None)
                if st == 400 and attempt < 3:
                    low = msg.lower()
                    if "effort" in low and "effort" not in dropped: dropped.add("effort"); continue
                    if ("response_format" in low or "json" in low) and "json" not in dropped: dropped.add("json"); continue
                if st in (429, 500, 502, 503, 529): time.sleep(2 ** attempt * 2); continue
                break
        return {"model": a.model, "item_id": it["item_id"], "raw": raw, "error": err, "sec": round(time.time() - t0, 2),
                "prompt_sha": hashlib.sha256(it["prompt"].encode()).hexdigest()[:12], "dropped": sorted(dropped), **meta}

    t0 = time.time()
    with f.open("a") as fh, ThreadPoolExecutor(a.workers) as ex:
        for n, r in enumerate(ex.map(one, todo), 1):
            fh.write(json.dumps(r) + "\n"); fh.flush()
            if n % 100 == 0: print(f"  {a.model} {n}/{len(todo)} {time.time()-t0:.0f}s", flush=True)
    print(f"{a.model} finished in {time.time()-t0:.0f}s dropped={sorted(dropped)}", flush=True)


if __name__ == "__main__":
    main()
