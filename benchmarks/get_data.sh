#!/usr/bin/env bash
# Downloads MNIST (PyTorch's public mirror of LeCun et al.) and Fashion-MNIST (Zalando Research) into benchmarks/data.
set -e; cd "$(dirname "$0")"; mkdir -p data; cd data
for f in train-images-idx3-ubyte train-labels-idx1-ubyte t10k-images-idx3-ubyte t10k-labels-idx1-ubyte; do
  [ -f mnist-$f.gz ] || curl -sfL -o mnist-$f.gz https://ossci-datasets.s3.amazonaws.com/mnist/$f.gz
  [ -f fashion-$f.gz ] || curl -sfL -o fashion-$f.gz https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/$f.gz
done
echo "done; checksums are checked when the data is loaded"
