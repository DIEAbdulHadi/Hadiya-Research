#!/bin/sh
# Score nine Markdown renderers on the CommonMark 0.31.2 spec and compare them on
# generated documents. Usage: ./run.sh            (100,000 documents)
#                             N=20000 SEED=3 ./run.sh
set -e
N=${N:-100000}; SEED=${SEED:-2}
HERE=$(cd "$(dirname "$0")" && pwd)
W=$HERE/work
mkdir -p "$W/src"
export MD_WORK="$W"
# References and spec
[ -d "$W/src/spec" ] || git clone -q https://github.com/commonmark/commonmark-spec.git "$W/src/spec"
(cd "$W/src/spec" && git show 0.31.2:spec.txt > "$W/spec_0312.txt")
[ -d "$W/src/cmark" ] || { git clone -q https://github.com/commonmark/cmark.git "$W/src/cmark" && (cd "$W/src/cmark" && git checkout -q 67e0430); }
(cd "$W/src/cmark" && cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=OFF -DBUILD_SHARED_LIBS=ON >/dev/null && cmake --build build -j4 >/dev/null)
export CMARK_LIB="$W/src/cmark/build/src/libcmark.so"
# Renderers
mkdir -p "$W/js" "$W/py" "$W/go" "$W/rust/src"
cp "$HERE/decoders/js/"* "$W/js/"; (cd "$W/js" && npm install --silent >/dev/null)
cp "$HERE/decoders/py/dec.py" "$W/py/"; [ -d "$W/py/lib" ] || pip3 install -q --target "$W/py/lib" markdown-it-py==4.3.0
cp "$HERE/decoders/go/"* "$W/go/"; (cd "$W/go" && GOTOOLCHAIN=auto GOFLAGS=-mod=mod go build -o mddec .)
cp "$HERE/decoders/rust/Cargo.toml" "$W/rust/"; cp "$HERE/decoders/rust/src/main.rs" "$W/rust/src/"; (cd "$W/rust" && cargo build --release -q)
render() { # $1 = input jsonl, $2 = output dir
  mkdir -p "$2"
  for r in commonmark markdown-it micromark marked; do (cd "$W/js" && node dec.mjs $r < "$1" > "$2/$r.jsonl"); done
  python3 -I "$W/py/dec.py" cmark < "$1" > "$2/cmark.jsonl"
  python3 -I "$W/py/dec.py" markdown-it-py < "$1" > "$2/markdown-it-py.jsonl"
  "$W/go/mddec" < "$1" > "$2/goldmark.jsonl"
  for r in pulldown-cmark comrak; do "$W/rust/target/release/mddec" $r < "$1" > "$2/$r.jsonl"; done
}
cd "$W"
python3 -I "$HERE/tools/spec_extract.py" spec_0312.txt spec_0312.json
python3 -I -c "
import json
with open('spec_0312.jsonl','w') as f:
    [f.write(json.dumps({'id':e['example'],'md':e['markdown']})+'\n') for e in json.load(open('spec_0312.json'))]"
render "$W/spec_0312.jsonl" "$W/spec_out"
(cd "$W/spec_out" && for f in *.jsonl; do mv "$f" "out_spec_$f"; done && python3 -I "$HERE/tools/score.py" ../spec_0312.json out_spec_*.jsonl)
python3 -I "$HERE/tools/gen.py" spec_0312.json "$N" "$SEED" nocr > gen.jsonl
render "$W/gen.jsonl" "$W/gen_out"
python3 -I "$HERE/tools/diffmd.py" gen_out gen.jsonl
echo "Shrink one renderer's differences:  MD_WORK=$W CMARK_LIB=$CMARK_LIB python3 -I $HERE/tools/minimize.py goldmark < cases.jsonl"
