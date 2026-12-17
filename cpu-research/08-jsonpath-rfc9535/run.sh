#!/bin/sh
# Score 8 JSONPath (RFC 9535) libraries on the official compliance test suite,
# then compare 7 of them on generated queries.
# Usage: ./run.sh      (50,000 generated queries)   or   N=5000 SEED=2 ./run.sh
# Needs: git, node + npm, python3 + pip, go, cargo.
set -e
N=${N:-50000}; SEED=${SEED:-1}; CTS_COMMIT=9c3681e0822c4ac3c806c5c9b07c3737bc7d82be
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work
mkdir -p "$W/js" "$W/py" "$W/go" "$W/rust/src" "$W/cts_out" "$W/gen_out"
[ -d "$W/cts" ] || git clone -q https://github.com/jsonpath-standard/jsonpath-compliance-test-suite.git "$W/cts"
git -C "$W/cts" checkout -q "$CTS_COMMIT"
cp "$HERE/decoders/js/"* "$W/js/"; [ -d "$W/js/node_modules" ] || (cd "$W/js" && npm install -s --no-audit --no-fund)
cp "$HERE/decoders/py/dec.py" "$W/py/"; [ -d "$W/py/lib" ] || pip3 install -q --target "$W/py/lib" python-jsonpath==2.4.1 jsonpath-rfc9535==2.2.0 regex==2026.12.10
cp "$HERE/decoders/go/"* "$W/go/"; (cd "$W/go" && go build -o jpdec .)
cp "$HERE/decoders/rust/Cargo.toml" "$HERE/decoders/rust/Cargo.lock" "$W/rust/"; cp "$HERE/decoders/rust/src/main.rs" "$W/rust/src/"; (cd "$W/rust" && cargo build --release -q)
cd "$W"
run_all() { # $1 = input, $2 = output dir, $3 = prefix, $4 = include jsonjoy (yes/no)
  for l in jsonpath-rfc9535 json-p3; do (cd js && node dec.mjs $l < "$1" > "$2/$3$l.jsonl"); done
  [ "$4" = yes ] && (cd js && node dec.mjs jsonjoy < "$1" > "$2/${3}jsonjoy.jsonl")
  for l in jsonpath-rfc9535-py python-jsonpath; do python3 -I py/dec.py $l < "$1" > "$2/$3$l.jsonl"; done
  go/jpdec < "$1" > "$2/${3}theory-jsonpath.jsonl"
  for l in serde_json_path jsonpath-rust; do rust/target/release/jpdec $l < "$1" > "$2/$3$l.jsonl" 2>/dev/null; done
}
python3 -I "$HERE/tools/cts_to_jsonl.py" cts/cts.json > cts.jsonl
run_all "$W/cts.jsonl" "$W/cts_out" out_cts_ yes
(cd cts_out && python3 -I "$HERE/tools/score.py" ../cts/cts.json out_cts_*.jsonl)
python3 -I "$HERE/tools/gen.py" "$N" "$SEED" > gen.jsonl
run_all "$W/gen.jsonl" "$W/gen_out" "" no
python3 -I "$HERE/tools/diffjp.py" gen_summary.json gen_out
