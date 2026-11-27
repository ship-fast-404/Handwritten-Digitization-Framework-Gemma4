#!/bin/bash
# Gemma 4 31B, verbatim-transcription prompt only, on a folder of images (GB10 / unified memory).
# Usage: bash scripts/run_verbatim_gemma4.sh <image folder>
set -uo pipefail
cd "$(dirname "$0")/.."
source .venv/bin/activate
export RXBENCH_CONFIG=${RXBENCH_CONFIG:-config_verbatim10_v2.yaml}
TAG=${RUN_TAG:-verbatim_gemma4_31b}
mkdir -p logs
echo "=== $(date -Is) start gemma4_31b on $1"
python scripts/evict_hf_page_cache.py
( while true; do sleep 20; python scripts/evict_hf_page_cache.py; done ) &
EVICT=$!
python -m rxbench run --input-dir "$1" --models gemma4_31b > logs/run_$TAG.log 2>&1
echo "=== $(date -Is) done exit=$?"
kill $EVICT 2>/dev/null
python scripts/evict_hf_page_cache.py
grep -E "^  gemma4_31b|error:" logs/run_$TAG.log | cut -c1-300
echo "=== ALL DONE"
