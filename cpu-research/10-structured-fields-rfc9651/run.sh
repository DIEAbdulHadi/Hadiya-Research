#!/bin/sh
# Score 5 Structured Field (RFC 9651) libraries on the official test suite, then compare them on
# generated fields. Usage: ./run.sh   or   N=5000 SEED=2 ./run.sh
# Needs: git, node + npm, python3 + pip, go, cargo.
set -e
N=${N:-50000}; SEED=${SEED:-1}; SUITE_COMMIT=d2631437ac370a3a231be9f1d71aa8bfbf91a007
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work
mkdir -p "$W/py" "$W/js" "$W/go" "$W/rust/src"
[ -d "$W/suite" ] || git clone -q https://github.com/httpwg/structured-field-tests.git "$W/suite"
git -C "$W/suite" checkout -q $SUITE_COMMIT
cp "$HERE/decoders/py/dec.py" "$W/py/"; [ -d "$W/py/lib" ] || pip3 install -q --target "$W/py/lib" http_sfv==0.9.9
cp "$HERE/decoders/js/"* "$W/js/"; [ -d "$W/js/node_modules" ] || (cd "$W/js" && npm install -s --no-audit --no-fund)
cp "$HERE/decoders/go/"* "$W/go/"; (cd "$W/go" && go build -o sfdec .)
cp "$HERE/decoders/rust/Cargo.toml" "$HERE/decoders/rust/Cargo.lock" "$W/rust/"; cp "$HERE/decoders/rust/src/main.rs" "$W/rust/src/"; (cd "$W/rust" && cargo build --release -q)
cd "$W"
run_all() { # $1 input, $2 output prefix
  TZ=UTC python3 -I py/dec.py < "$1" > "${2}http_sfv.jsonl"
  for l in structured-headers structured-field-values; do (cd js && node dec.mjs $l < "../$1" > "../${2}$l.jsonl"); done
  go/sfdec < "$1" > "${2}httpsfv.jsonl"
  rust/target/release/sfdec < "$1" > "${2}sfv.jsonl" 2>/dev/null
}
python3 -I "$HERE/tools/cts_to_jsonl.py" suite > cts.jsonl
run_all cts.jsonl out_cts_
python3 -I "$HERE/tools/score.py" cts.jsonl http_sfv=out_cts_http_sfv.jsonl loose=structured-headers=out_cts_structured-headers.jsonl \
  loose=structured-field-values=out_cts_structured-field-values.jsonl httpsfv=out_cts_httpsfv.jsonl sfv=out_cts_sfv.jsonl
python3 -I "$HERE/tools/gen.py" "$N" "$SEED" > gen.jsonl
run_all gen.jsonl rg_
python3 -I "$HERE/tools/diffsf.py" gen.jsonl .
