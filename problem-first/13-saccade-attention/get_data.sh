#!/bin/sh
# MNIST (LeCun et al.), PyTorch's public mirror. The 60x60 cluttered images are built by saccade.py.
set -e; mkdir -p data
for f in train-images-idx3-ubyte train-labels-idx1-ubyte t10k-images-idx3-ubyte t10k-labels-idx1-ubyte; do
  [ -f data/$f.gz ] || curl -sfL -o data/$f.gz https://ossci-datasets.s3.amazonaws.com/mnist/$f.gz
done
# pip install torch numpy scipy
# sh run_sacc.sh   (paths inside: point it at data/; about 40 minutes a seed on 4 CPU cores)
# python3 seeds_analyse.py sacc results results/summary.json > results.txt
