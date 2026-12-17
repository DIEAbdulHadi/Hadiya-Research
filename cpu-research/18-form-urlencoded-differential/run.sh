#!/bin/sh
# One command: install the eleven form-encoding parsers at the versions I tested, generate N query strings
# (default 20,000, SEED 1) with the pairs the WHATWG URL Standard's parser gives, run every parser and compare.
# Needs Python 3.10+, Node 22+ with npm, Go 1.24+, cargo and Ruby 3 with gem.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o qsdec .)
(cd rust && cargo build -q --release)
mkdir -p rb/gems && GEM_HOME=$W/rb/gems gem install -q --no-document rack -v 3.2.9
rm -f cases.jl; python3 -I tools/gen.py cases.jl ${N:-20000} ${SEED:-1}
sh tools/run.sh cases.jl r
python3 -I tools/compare.py cases.jl r
