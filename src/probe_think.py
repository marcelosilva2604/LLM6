"""For each model, record whether the Ollama API accepted think=false (HTTP 200) or required the fallback (HTTP 400)."""
import json, urllib.request, urllib.error
models = [m["tag"] for m in json.load(open("results/model_manifest.json"))]
out = {}
for m in models:
    body = {"model": m, "stream": False, "think": False, "format": "json", "options": {"temperature": 0, "seed": 1, "num_predict": 16, "num_ctx": 2048},
            "messages": [{"role": "user", "content": 'Reply with only {"answer": "yes"}.'}]}
    req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        urllib.request.urlopen(req, timeout=600).read(); out[m] = "accepted (HTTP 200)"
    except urllib.error.HTTPError as e:
        out[m] = f"HTTP {e.code}: fallback without the think parameter"
    print(m, out[m], flush=True)
json.dump(out, open("results/think_probe.json", "w"), indent=1)
