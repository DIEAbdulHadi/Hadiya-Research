#!/bin/sh
# LoCoMo (Maharana et al. 2024), from the authors' repository snap-research/locomo.
set -e
mkdir -p data
curl -sL -o data/locomo10.json https://raw.githubusercontent.com/snap-research/locomo/main/data/locomo10.json
# pip install rank-bm25 scipy numpy
# python3 locomo_test.py data/locomo10.json results/locomo.json
# python3 ../summarise.py locomo results/locomo.json > results.txt
