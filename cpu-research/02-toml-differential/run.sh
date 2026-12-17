#!/bin/sh
# One command: build the five decoders, generate N edge-case TOML files
# (default 20000, seed 1), and compare every parser on them and on the
# official toml-test cases. Needs: cargo, go, node + npm, python3 (3.11+).
set -e
HERE=$(cd "$(dirname "$0")" && pwd); N=${N:-20000}; SEED=${SEED:-1}
(cd $HERE/decoders/rust && cargo build -q --release)
(cd $HERE/decoders/go && GOFLAGS=-mod=mod go build -o tomldec .)
(cd $HERE/decoders/js && npm install -q --no-audit --no-fund)
mkdir -p $HERE/work && cd $HERE/work
# the tools expect the decoders next to them, as in my working layout
for d in rust go js py; do ln -sfn $HERE/decoders/$d $d; done
ln -sfn $HERE/tools tools
python3 -I tools/gen.py gen $N $SEED
python3 -I tools/difftoml.py result-generated.json gen
python3 -I tools/classify.py result-generated.json
