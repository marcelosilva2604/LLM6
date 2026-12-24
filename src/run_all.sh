#!/bin/zsh
# Confirmatory run: nine local models in sequence, resume-safe. Logs to logs/run_all.log
cd "$(dirname "$0")/.."
for m in gemma3:27b mistral-small3.2:24b phi4:14b qwen3.8:27b-q4_K_M medgemma:27b-it-q4_K_M granite4.2:30b-q4_K_M glm-4.7-flash:latest nemotron-3.5-lightning:30b-a3b-q4_K_M olmo-3:32b; do
  python3 -I src/run_local.py --items data/items_main.jsonl data/items_main_recall.jsonl --models "$m" --out results/raw >> logs/run_all.log 2>&1
done
echo "ALL DONE $(date)" >> logs/run_all.log
