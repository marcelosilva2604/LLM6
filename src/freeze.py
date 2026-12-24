"""Record SHA-256 hashes of code and item files, the model manifest and decoding settings before the confirmatory run."""
import hashlib, json, subprocess, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["src/vignettes.py", "src/run_local.py", "src/score.py", "data/items_main.jsonl", "data/items_main_recall.jsonl",
         "rules/candidates/_verificado.json"]


def sha(p):
    return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()


def main():
    models = subprocess.run(["ollama", "list"], capture_output=True, text=True).stdout.strip().splitlines()
    out = {"frozen_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
           "files": {f: sha(f) for f in FILES},
           "decoding": {"temperature": 0, "seed": 1, "num_predict": 64, "num_ctx": 2048, "format": "json", "think": False},
           "ollama_list": models, "item_seed_main": 20261223, "item_seed_pilot": 20261201}
    (ROOT / "docs/FREEZE.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:1500])


if __name__ == "__main__":
    main()
