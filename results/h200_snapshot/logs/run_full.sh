#!/usr/bin/env bash
# Full filter-1 run on one database corpus (data/$CORPUS/papers.csv), final 3-model pipeline, one GPU.
# Usage: CORPUS=acm GPU=5 nohup ~/run_full.sh > ~/acm_full.log 2>&1 &
set -u
: "${CORPUS:?set CORPUS, e.g. CORPUS=acm}"
cd ~/llm-rsl-filter
[ -f "data/$CORPUS/papers.csv" ] || { echo "missing data/$CORPUS/papers.csv"; exit 1; }
export BUILDX_BUILDER=default ENV_FILE=configs/full_run.env HOST_UID=$(id -u) HOST_GID=$(id -g)
export HOST_MODEL_STORE_DIR=/data/nvme2n1p1/$USER/llm-rsl-filter/models
export HOST_MODELS_CACHE_DIR=/data/nvme2n1p1/$USER/llm-rsl-filter/models-cache
docker compose build -q llm-rsl-filter || { echo "build failed"; exit 1; }
echo "$(date -Is) START $CORPUS"
docker compose run --rm -T -e CUDA_VISIBLE_DEVICES=${GPU:-1} -e INPUT_CSV=data/$CORPUS/papers.csv \
  -e OUTPUT_DIR=output/${CORPUS}_full -e RESUME=${RESUME:-false} llm-rsl-filter
RC=$?
echo "$(date -Is) EXIT $RC"
