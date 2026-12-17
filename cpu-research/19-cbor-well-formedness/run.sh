#!/bin/sh
# One command: build nine CBOR decoders at the versions I tested (cbor2 in C and pure Python, cbor-x, cbor, cborg,
# fxamacker/cbor, ciborium, minicbor, the cbor gem), build the test inputs (RFC 8949 appendix A and appendix F vectors,
# invalid UTF-8, trailing bytes, truncations; N generated well-formed items, default 50,000; 20,000 mutated items),
# and count for each decoder what it accepts and refuses against the RFC 8949 appendix C well-formedness check in
# tools/wellformed.py. FIXED=1 also clones minicbor, cbor-ruby, cbor-x, node-cbor and ciborium at the commits I
# tested, runs each project's own tests before and after my patch in fixes/ (through the stand-ins in tools/standins
# where the test runner is a development dependency I did not install), and reruns the decoders on the patched code.
# Needs Python 3.10+, Node 22.12+ with npm, Go 1.24+, cargo, Ruby 3 with gem and make, and git.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W/src && cd $W
cp -r $HERE/decoders/* $HERE/tools .
export CBOR_NATIVE_ACCELERATION_DISABLED=true
[ -d venv ] || python3 -m venv venv; venv/bin/pip -q install cbor2==6.3.0
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o cbordec .) && (cd rust && cargo build -q --release)
mkdir -p rb/gems && GEM_HOME=$W/rb/gems gem install -q --no-document cbor -v 0.6.2.2
[ -d src/test-vectors ] || git clone -q https://github.com/cbor/test-vectors.git src/test-vectors
(cd src/test-vectors && git checkout -q aba89b653e484bc8573c22f3ff35641d79dfd8c1)
python3 -I tools/vectors.py src/test-vectors/appendix_a.json cases.jl
python3 -I tools/genitems.py items.jl ${N:-50000} ${SEED:-1}
python3 -I tools/mutate.py items.jl mut.jl 20000 ${SEED:-1}
sh tools/run.sh cases.jl r1; sh tools/run.sh items.jl i1; sh tools/run.sh mut.jl m1
L="cbor2 cbor2-pure cbor-x cbor cborg fxamacker ciborium minicbor ruby-cbor"
echo "== Test vectors"; python3 -I tools/compare.py cases.jl r1 $L
echo "== Generated well-formed items"; python3 -I tools/items.py i1 $L
echo "== Mutated items"; python3 -I tools/mutated.py mut.jl m1 $L
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun with my patches."; exit 0; }
get() { [ -d src/$1 ] || git clone -q $2 src/$1; (cd src/$1 && git checkout -q -f $3 && git clean -qfdx -e node_modules -e test-vectors); }
get minicbor https://github.com/twittner/minicbor.git 3ea33ad213ee311942a59997233097c5b398df14
get cbor-ruby https://github.com/cabo/cbor-ruby.git a62ff824bc59335a2e6b659d83a6f0f07d91e84f
get cbor-x https://github.com/kriszyp/cbor-x.git b36f2c2d32cb5c67909e1c64f0e9478009320caf
get node-cbor https://github.com/hildjj/node-cbor.git ff173482b2f461509a28d7db36aeea67aad0d721
get ciborium https://github.com/enarx/ciborium.git 00279e48e75ecf9546aae36f6d004447c676065b
[ -d src/node-cbor/test-vectors/.git ] || { rm -rf src/node-cbor/test-vectors; git clone -q https://github.com/hildjj/test-vectors.git src/node-cbor/test-vectors; }
(cd src/node-cbor/test-vectors && git checkout -q cbab23c3fa16a0c9323e1bdc4783e6bbc3a2966d)
ST=$HERE/tools/standins
mkdir -p src/cbor-x/node_modules src/node-cbor/packages/cbor/node_modules
rm -rf src/cbor-x/node_modules/chai && cp -r $ST/mocha/chai src/cbor-x/node_modules/
for m in ava p-event; do rm -rf src/node-cbor/packages/cbor/node_modules/$m; cp -r $ST/ava-cjs/$m src/node-cbor/packages/cbor/node_modules/; done
rm -rf src/node-cbor/packages/cbor/node_modules/nofilter && cp -r js/node_modules/nofilter src/node-cbor/packages/cbor/node_modules/
rbuild() { (cd src/cbor-ruby/ext/cbor && ruby extconf.rb >/dev/null && make -s >/dev/null 2>&1 && cp cbor.so ../../lib/cbor/); }
own() {
  echo "-- minicbor (cargo test)"; (cd src/minicbor && cargo test -q -p minicbor --features std,half 2>&1 | grep "test result" | grep -v " 0 passed")
  echo "-- cbor-ruby (spec/*_spec.rb, RSpec stand-in)"; rbuild; (cd src/cbor-ruby && ruby -I lib -I spec $ST/rspec-standin.rb spec/*_spec.rb 2>&1 | grep -A9 "passed,")
  echo "-- cbor-x (tests/test*.js except test-keymap.js, which needs the native cbor-extract; mocha stand-in)"
  (cd src/cbor-x && for f in tests/test*.js; do [ $f = tests/test-keymap.js ] && continue; node $ST/mocha/run-mocha-tdd.mjs $f 2>&1 | grep -E "^FAIL|^pass" | sed "s|^pass|$f: pass|"; done)
  echo "-- node-cbor (packages/cbor/test/*.ava.js except garbage.ava.js, which needs the garbage package; ava stand-in)"
  (cd src/node-cbor/packages/cbor && for f in test/*.ava.js; do [ $f = test/garbage.ava.js ] && continue; node $f 2>&1 | grep -E "passed|FAIL" | sed "s|^\([0-9]\)|$f: \1|"; done)
}
echo "== Own tests, unpatched code"; own
for p in minicbor:minicbor-skip-well-formed cbor-ruby:cbor-ruby-well-formed cbor-x:cbor-x-two-byte-simple-values node-cbor:node-cbor-64-bit-tag-numbers; do
  (cd src/${p%%:*} && git apply $HERE/fixes/${p##*:}.patch); done
echo "== Own tests with my patches (the cbor-ruby, cbor-x and node-cbor patches add tests; README says what they give on the unpatched code)"; own
(cd rust-main && cargo build -q --release)
for s in cases:r1 items:i1 mut:m1; do f=${s%%:*}.jl; p=${s##*:}
  rust-main/target/release/cbordec minicbor < $f > ${p}_minicbor-fixed.jl
  rust-main/target/release/cbordec ciborium < $f > ${p}_ciborium-main.jl
  ruby -I src/cbor-ruby/lib rb/dec.rb < $f > ${p}_ruby-fixed.jl
  CBORX_SRC=$W/src/cbor-x/node-index.js node js/dec.mjs cbor-x < $f > ${p}_cbor-x-fixed.jl
  CBOR_SRC=$W/src/node-cbor/packages/cbor node js/dec.mjs cbor < $f > ${p}_cbor-fixed.jl; done
F="minicbor minicbor-fixed ruby-cbor ruby-fixed cbor-x cbor-x-fixed cbor cbor-fixed ciborium ciborium-main"
echo "== Test vectors, patched"; python3 -I tools/compare.py cases.jl r1 $F
echo "== Generated items, patched"; python3 -I tools/items.py i1 $F
echo "== Mutated items, patched"; python3 -I tools/mutated.py mut.jl m1 $F
