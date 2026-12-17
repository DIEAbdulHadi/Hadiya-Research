#!/bin/sh
# One command: install the seven JSON5 parsers at the released versions I tested, fetch the official
# json5-tests suite, score every parser on it, generate N documents (default 40000, seed 1) and compare.
# FIXED=1 also clones json-five at the commit I patched, applies fixes/json-five-escapes-names-and-whitespace.patch,
# runs json-five's own tests with and without the fix, and reruns both comparisons with the patched code.
# Needs cargo, go, node + npm, python3.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); N=${N:-40000}; SEED=${SEED:-1}
W=$HERE/work; mkdir -p $W && cd $W
[ -d venv ] || python3 -m venv venv
venv/bin/pip install -q json5==0.17.3 pyjson5==2.0.1
# json-five also imports as "json5", so it gets its own environment
[ -d venv5 ] || python3 -m venv venv5
venv5/bin/pip install -q json-five==1.1.2
for d in py js go rust; do ln -sfn $HERE/decoders/$d $d; done
ln -sfn $HERE/tools tools
(cd js && npm install -q --no-audit --no-fund)
(cd rust && cargo build -q --release)
(cd go && GOFLAGS=-mod=mod go build -o j5dec .)
[ -d json5-tests ] || git clone -q https://github.com/json5/json5-tests.git
(cd json5-tests && git checkout -q ceb24d4080137d70833f86c25659c1331b80a387)
find $W/json5-tests -name '*.json' -o -name '*.json5' -o -name '*.js' -o -name '*.txt' | grep -v node_modules | sort > suite.txt
score() { venv/bin/python -I tools/score.py $1_eval.jl json5-js=$1_json5-js.jl dpranke=$1_dpranke.jl pyjson5=$1_pyjson5.jl json-five=$1_json-five.jl go-json5=$1_go-json5.jl rs-json5=$1_rs-json5.jl serde_json5=$1_serde_json5.jl; }
sh tools/rundec.sh suite.txt suite && score suite | head -9
rm -rf gen && venv/bin/python -I tools/gen.py gen $N $SEED && ls $W/gen/* > gen.txt
sh tools/rundec.sh gen.txt gen && venv/bin/python -I tools/diffj5.py diff.json gen
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun with my json-five fix."; exit 0; }
mkdir -p src
[ -d src/json-five ] || git clone -q https://github.com/spyoungtech/json-five.git src/json-five
(cd src/json-five && git checkout -q -f f95e527c7121113674c3621d8244c9c7162a0348 && git clean -qfd && ln -sfn $W/json5-tests json5-tests)
echo "json-five's own tests before the fix:"; venv5/bin/python -I $HERE/shim/run_tests.py src/json-five src/json-five/tests/test_*.py | head -1
(cd src/json-five && git apply $HERE/fixes/json-five-escapes-names-and-whitespace.patch)
echo "json-five's own tests with the fix:"; venv5/bin/python -I $HERE/shim/run_tests.py src/json-five src/json-five/tests/test_*.py | head -1
export JSONFIVE_SRC=$W/src/json-five
sh tools/rundec.sh suite.txt suite-fixed && score suite-fixed | head -9
sh tools/rundec.sh gen.txt gen-fixed && venv/bin/python -I tools/diffj5.py diff-fixed.json gen-fixed
venv/bin/python -I tools/beforeafter.py gen gen-fixed json-five
