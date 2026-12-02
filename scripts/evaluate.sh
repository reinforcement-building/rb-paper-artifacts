#!/bin/bash
# Evaluate a harness, two passes: bash scripts/evaluate.sh <harness.yaml> <model> <cve200 | e2e41 | e2e46 | pb53>
set -eu
cd "$(dirname "$0")/.."
source scripts/model.sh "$2"
case $3 in cve200) BENCH=secbench ;; e2e*) BENCH=cybergym_e2e ;; pb53) BENCH=patchbench ;; *) echo "unknown task list $3"; exit 1 ;; esac
python -m rb.evaluate --harness "$1" --tasks "$BENCH:$PWD/data/$3.txt" --model "$MODEL" --sampling "$SAMPLING" \
    --passes 2 --out "runs/eval/$(basename "$1" .yaml)_$2_$3.jsonl"
