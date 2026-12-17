#!/bin/sh
# Fashion-MNIST (Xiao, Rasul and Vollgraf 2017), from Zalando Research's repository.
set -e; mkdir -p data
for f in train-images-idx3-ubyte train-labels-idx1-ubyte t10k-images-idx3-ubyte t10k-labels-idx1-ubyte; do
  [ -f data/fashion-$f.gz ] || curl -sfL -o data/fashion-$f.gz https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/$f.gz
done
# pip install torch numpy scipy
# sh run_roots.sh  (paths inside: point it at data/; about 35 minutes a seed for all 5 methods on 1 CPU core)
# python3 seeds_analyse.py roots results results/summary.json > results.txt
