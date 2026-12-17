#!/bin/sh
# Compare five SemVer libraries with a reference written from the spec.
# Usage: ./run.sh   (100,000 parse cases and 100,000 comparisons)
set -e
NP=${NP:-100000}; NC=${NC:-100000}; SEED=${SEED:-1}
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work
mkdir -p "$W/js" "$W/py" "$W/go" "$W/rust/src" "$W/out"
python3 -I "$HERE/tools/ref.py"
cp "$HERE/decoders/js/"* "$W/js/"; (cd "$W/js" && npm install --silent >/dev/null)
cp "$HERE/decoders/py/dec.py" "$W/py/"; [ -d "$W/py/lib" ] || pip3 install -q --target "$W/py/lib" semver==3.2.1
cp "$HERE/decoders/go/"* "$W/go/"; (cd "$W/go" && GOTOOLCHAIN=auto GOFLAGS=-mod=mod go build -o svdec .)
cp "$HERE/decoders/rust/Cargo.toml" "$W/rust/"; cp "$HERE/decoders/rust/src/main.rs" "$W/rust/src/"; (cd "$W/rust" && cargo build --release -q)
cd "$W"
python3 -I "$HERE/tools/gen.py" "$NP" "$NC" "$SEED" > cases.jsonl
python3 -I "$HERE/tools/refdec.py" < cases.jsonl > out/ref.jsonl
node js/dec.js < cases.jsonl > out/node-semver.jsonl
python3 -I py/dec.py < cases.jsonl > out/python-semver.jsonl
go/svdec xmod < cases.jsonl > out/go-xmod.jsonl
go/svdec masterminds < cases.jsonl > out/masterminds.jsonl
rust/target/release/svdec < cases.jsonl > out/rust-semver.jsonl
python3 -I "$HERE/tools/diffsv.py" cases.jsonl out
