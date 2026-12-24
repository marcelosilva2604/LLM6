#!/bin/zsh
# Waits for the main run to finish, then runs the secondary (brief reasoning) arm for three models fixed in advance.
cd "$(dirname "$0")/.."
until grep -q "ALL DONE" logs/run_all.log; do sleep 60; done
python3 -I src/reason_arm.py run --models phi4:14b glm-4.7-flash:latest nemotron-3.5-lightning:30b-a3b-q4_K_M >> logs/run_reason.log 2>&1
echo "REASON DONE $(date)" >> logs/run_reason.log
