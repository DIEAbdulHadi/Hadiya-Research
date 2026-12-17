#!/bin/sh
# MELD (Poria et al. 2019), from the authors' repository declare-lab/MELD (labels only; no audio or video needed).
set -e
mkdir -p data
for f in train_sent_emo dev_sent_emo test_sent_emo; do
  curl -sL -o data/$f.csv https://raw.githubusercontent.com/declare-lab/MELD/master/data/MELD/$f.csv
done
# pip install scikit-learn scipy numpy
# python3 meld_test.py data results/meld_results.json
# python3 ../../10-arrhenius-memory/summarise.py meld results/meld_results.json > results.txt
