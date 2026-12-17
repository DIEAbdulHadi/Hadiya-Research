#!/bin/sh
# One command: build the seven YAML decoders, score them on the official
# yaml-test-suite, generate N documents (default 20000, seed 1) and compare.
# Needs: cargo, go, node + npm, python3 with pip, and PyYAML built with libyaml.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); N=${N:-20000}; SEED=${SEED:-1}
(cd $HERE/decoders/rust && cargo build -q --release)
(cd $HERE/decoders/go && GOFLAGS=-mod=mod go build -o yamldec .)
(cd $HERE/decoders/js && npm install -q --no-audit --no-fund)
python3 -m pip install -q --target $HERE/decoders/py/lib ruamel.yaml
mkdir -p $HERE/work && cd $HERE/work
for d in rust go js py; do ln -sfn $HERE/decoders/$d $d; done
ln -sfn $HERE/tools tools
[ -d yts ] || git clone -q --depth 1 -b data https://github.com/yaml/yaml-test-suite.git yts
python3 -I tools/suite.py yts result-suite.json
python3 -I tools/gen.py gen $N $SEED
python3 -I tools/diffyaml.py result-generated.json gen
