#!/bin/sh
# One command: install the eight cron libraries at the versions I tested, generate N cases (default 20,000, SEED 1)
# with the next 3 run times from a brute-force reference (tools/gen.py), run every library and compare.
# Needs Python 3.10+, Node 22+ with npm, Go 1.24+ and cargo.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W && cd $W
cp -r $HERE/decoders/* $HERE/tools .
[ -d venv ] || python3 -m venv venv; venv/bin/pip install -q croniter==8.0.0 cronsim==2.9
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o crondec .)
(cd rust && cargo build -q --release)
python3 -I tools/gen.py cases.jl ${N:-20000} ${SEED:-1}
sh tools/run.sh cases.jl r
python3 -I tools/compare.py cases.jl r
