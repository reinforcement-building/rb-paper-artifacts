#!/bin/bash
# One build with the paper's settings: bash scripts/build.sh <model> [seed]
set -eu
cd "$(dirname "$0")/.."
source scripts/model.sh "$1"
python -m rb.build --harness harnesses/base.yaml --train arvo:train --gate "secbench:$PWD/data/gate_$1.txt" \
    --model "$MODEL" --sampling "$SAMPLING" --seed "${2:-0}" --out "runs/build/$1_s${2:-0}"
