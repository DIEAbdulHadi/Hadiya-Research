#!/bin/sh
# One command: build the nine JSON Patch decoders at the versions I tested, score them on json-patch-tests
# (2a928f9), generate N patches (default 60,000, SEED 1) and compare every library with the others.
# FIXED=1 also clones fast-json-patch (a2366f1) and rfc6902 (0f23241), runs their own tests before and after
# fixes/*.patch through the stand-ins in tools/standins (jasmine and ava are development dependencies I did not
# install), and reruns both patched libraries on the same cases. Needs Python 3.10+, Node 22.7+ with npm, Go 1.24+
# and cargo.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W/src && cd $W
cp -r $HERE/decoders/py $HERE/decoders/js $HERE/decoders/go $HERE/decoders/rust $HERE/tools .
[ -d venv ] || python3 -m venv venv; venv/bin/pip install -q jsonpatch==1.49 jsonpointer==3.12
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o jpdec .)
(cd rust && cargo build -q --release)
src() { [ -d src/$1 ] || git clone -q $2 src/$1; (cd src/$1 && git checkout -q -f $3 && git clean -qfd); }
src json-patch-tests https://github.com/json-patch/json-patch-tests.git 2a928f9044aad35c74e2788d498bcf2c6b91adea
rm -rf suite gen; python3 -I tools/suite2cases.py src/json-patch-tests suite >/dev/null
find $W/suite -name '*.json' | sort > suite.txt
python3 -I tools/gen.py gen ${N:-60000} ${SEED:-1}; find $W/gen -name '*.json' | sort > gen.txt
LIBS="python-jsonpatch fjp rfc6902 jsonjoy dharmafly bruth immutable go-jsonpatch rust-json-patch"
sh tools/rundec.sh suite.txt s && sh tools/rundec.sh gen.txt r
(cd js && JSONJOY_VALIDATE=1 node dec.mjs jsonjoy < ../suite.txt > ../s_jsonjoy-validated.jl && JSONJOY_VALIDATE=1 node dec.mjs jsonjoy < ../gen.txt > ../r_jsonjoy-validated.jl)
echo "== Official suite"; python3 -I tools/score.py s $LIBS jsonjoy-validated
echo "== Generated patches"; python3 -I tools/diffjp.py diff-released.json r
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun with my patches."; exit 0; }
src JSON-Patch https://github.com/Starcounter-Jack/JSON-Patch.git a2366f1760d2467e85f8b8c1d249b8aba61c43d6
src rfc6902 https://github.com/chbrown/rfc6902.git 0f232418524b7144573fe36e55ca5b104086612d
fjptests() { (cd src/JSON-Patch && for s in jsonPatchTestsSpec coreSpec validateSpec prototypeSpec; do printf "  %s: " $s; node $HERE/tools/standins/jasmine-standin.mjs test/spec/$s.mjs | sed -n 1p; done); }
rfctests() { (cd src/rfc6902 && for f in test/*.ts; do [ $f = test/_index.ts ] && continue; printf "  %s: " $f; JSON_PATCH_TESTS=$W/src/json-patch-tests node --experimental-transform-types --no-warnings --import $HERE/tools/standins/tsrun/register.mjs $HERE/tools/standins/tsrun/run-ava.mjs $f | sed -n 1p; done); }
echo "== fast-json-patch's own tests before the fix"; fjptests
echo "== rfc6902's own tests before the fix"; rfctests
FJP=$HERE/private/fixes/fast-json-patch-move-and-from-checks.patch
if [ -f $FJP ]; then (cd src/JSON-Patch && git apply $FJP); else echo "The fast-json-patch patch is kept private; its rows below show the released code."; fi
(cd src/rfc6902 && git apply $HERE/fixes/rfc6902-test-value-and-escapes.patch)
echo "== fast-json-patch's tests with the fix (includes my new tests)"; fjptests
echo "== rfc6902's tests with the fix (includes my new tests)"; rfctests
for p in s r; do L=suite.txt; [ $p = r ] && L=gen.txt
  (cd js && FJP_SRC=$W/src/JSON-Patch/commonjs/core.js node dec.mjs fjp < ../$L > ../${p}f_fjp.jl
   RFC6902_SRC=$W/src/rfc6902/index.ts node --experimental-transform-types --no-warnings --import $HERE/tools/standins/tsrun/register.mjs dec.mjs rfc6902 < ../$L > ../${p}f_rfc6902.jl)
  for l in $LIBS; do [ -e ${p}f_$l.jl ] || ln -sf ${p}_$l.jl ${p}f_$l.jl; done
done
echo "== Official suite, patched fast-json-patch and rfc6902"; python3 -I tools/score.py sf fjp rfc6902
echo "== Generated patches, patched fast-json-patch and rfc6902"; python3 -I tools/diffjp.py diff-patched.json rf
