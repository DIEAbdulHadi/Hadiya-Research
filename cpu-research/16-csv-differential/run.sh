#!/bin/sh
# One command: build the eight CSV readers and seven writers at the versions I tested, generate N files and N tables
# (default 20,000 each, SEED 1), compare every reader with the records the RFC 4180 grammar gives, and read every
# writer's output back with a strict RFC 4180 reader. FIXED=1 also clones d3-dsv (485751b), runs its own tests
# before and after fixes/d3-dsv-keep-one-empty-field-rows.patch through the stand-ins in tools/standins (vitest and
# csv-spectrum are development dependencies I did not install), and reruns its writer.
# Needs Python 3.10+, Node 22.7+ with npm, Go 1.24+, cargo and Ruby 3 with gem.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W/src && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
(cd go-read && go build -o csvdec .) && (cd go-write && go build -o csvenc .)
(cd rust-read && cargo build -q --release) && (cd rust-write && cargo build -q --release)
mkdir -p rb/gems && GEM_HOME=$W/rb/gems gem install -q --no-document csv -v 3.3.7
rm -rf gen tables; python3 -I tools/gen.py gen ${N:-20000} ${SEED:-1}; find $W/gen -name '*.csv' | sort > gen.txt
python3 -I tools/genrows.py tables ${N:-20000} ${SEED:-1}; find $W/tables -name '*.json' | sort > tables.txt
sh tools/rundec.sh gen.txt r && sh tools/runenc.sh tables.txt w
echo "== Readers"; python3 -I tools/compare.py r
echo "== Writers"; python3 -I tools/roundtrip.py w
echo "== Each JS library's own write-then-read"; for l in papaparse d3-dsv csv; do (cd js && node self.mjs $l < ../tables.txt | sed -n 1p); done
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun with my patch."; exit 0; }
[ -d src/d3-dsv ] || git clone -q https://github.com/d3/d3-dsv.git src/d3-dsv
(cd src/d3-dsv && git checkout -q -f 485751b00344f95f0fd9aee75e262ee09eef7f88 && git clean -qfd)
T="node --experimental-transform-types --no-warnings --import $HERE/tools/standins/tsrun/register.mjs $HERE/tools/standins/tsrun/run-tests.mjs"
echo "== d3-dsv's own tests before the fix"; (cd src/d3-dsv && D3DSV_SELF=$W/src/d3-dsv/src/index.js TZ=America/Los_Angeles $T test/*-test.js | sed -n 1p)
(cd src/d3-dsv && git apply $HERE/fixes/d3-dsv-keep-one-empty-field-rows.patch)
echo "== d3-dsv's tests with the fix (2 new tests, 3 expectations changed)"; (cd src/d3-dsv && D3DSV_SELF=$W/src/d3-dsv/src/index.js TZ=America/Los_Angeles $T test/*-test.js | sed -n 1p)
(cd js && D3DSV_SRC=$W/src/d3-dsv/src/index.js node enc.mjs d3-dsv < ../tables.txt > ../wf_d3-dsv.jl)
echo "== Patched d3-dsv writer"; python3 -I tools/roundtrip.py wf d3-dsv
echo "== Patched d3-dsv own write-then-read"; (cd js && D3DSV_SRC=$W/src/d3-dsv/src/index.js node self.mjs d3-dsv < ../tables.txt | sed -n 1p)
