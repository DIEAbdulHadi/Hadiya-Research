#!/bin/sh
# Compare RFC 3339 timestamp parsers with a reference written from RFC 3339.
# Usage: ./run.sh      (200,000 timestamps)   or   N=20000 SEED=2 ./run.sh
set -e
N=${N:-200000}; SEED=${SEED:-1}
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work
mkdir -p "$W/py" "$W/go" "$W/rust/src" "$W/out"
python3 -I "$HERE/tools/ref.py"
cp "$HERE/decoders/py/dec.py" "$W/py/"; [ -d "$W/py/lib" ] || pip3 install -q --target "$W/py/lib" ciso8601==2.4.1 python-dateutil==4.0.0
cp "$HERE/decoders/go/"* "$W/go/"; (cd "$W/go" && go build -o dtdec .)
cp "$HERE/decoders/rust/Cargo.toml" "$W/rust/"; cp "$HERE/decoders/rust/src/main.rs" "$W/rust/src/"; (cd "$W/rust" && cargo build --release -q)
cd "$W"
python3 -I "$HERE/tools/gen.py" "$N" "$SEED" > cases.jsonl
python3 -I "$HERE/tools/refdec.py" < cases.jsonl > out/ref.jsonl
go/dtdec < cases.jsonl > out/go-time.jsonl
go/dtdec strict < cases.jsonl > out/go-time-strict.jsonl
for r in chrono time jiff; do rust/target/release/dtdec $r < cases.jsonl > out/$r.jsonl; done
for p in ciso8601 dateutil fromisoformat; do python3 -I py/dec.py $p < cases.jsonl > out/$p.jsonl; done
python3 -I "$HERE/tools/diffdt.py" cases.jsonl out
