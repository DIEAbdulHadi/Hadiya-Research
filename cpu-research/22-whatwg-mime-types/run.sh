#!/bin/sh
# One command: score three WHATWG MIME type parsers on the WPT MIME type cases (958) and on N generated strings
# (default 30,000, SEED 1) against tools/ref.py: whatwg-mimetype 5.0.0, Node's util.MIMEType on Node 22.23.5, 24.24.0
# and 26.15.0, and the Blob type that fetch's Response.blob() gives for a Content-Type header (undici 6.29.1, 7.30.4
# and 8.14.1, the copies bundled in those Nodes, plus the undici 6.29.2 and 7.30.5 packages). Also runs the WPT
# fetch/content-type cases through Request and Response on each Node.
# FIXED=1 also fetches Node v22.23.5's lib/internal/mime.js and MIME tests and undici v7.30.5, runs their own tests
# before and after my two patches in fixes/, and rescores the patched parsers.
# Needs Node 22+ with npm, Python 3.10+ and git. npm downloads the three Node versions.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W/src && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
N22=$W/js/node_modules/node22/bin/node; N24=$W/js/node_modules/node24/bin/node; N26=$W/js/node_modules/node26/bin/node
fetch_at() { # DIR URL REV PATHS...: shallow, sparse checkout of one revision
  d=$1; u=$2; v=$3; shift 3
  [ -d src/$d/.git ] || { git init -q src/$d; git -C src/$d remote add origin $u; }
  git -C src/$d sparse-checkout set --no-cone "$@"; git -C src/$d fetch -q --depth 1 --filter=blob:none origin $v
  git -C src/$d checkout -q -f FETCH_HEAD
}
fetch_at wpt https://github.com/web-platform-tests/wpt.git 56b507d6ca47266a0522c4742401639a06535919 \
  /mimesniff/mime-types/resources/ /fetch/content-type/resources/
python3 -I tools/wpt.py src/wpt/mimesniff/mime-types/resources wpt.jl
python3 -I tools/gen.py gen.jl ${N:-30000} ${SEED:-1}
for f in wpt:w1 gen:g1; do c=${f%%:*}.jl; p=${f##*:}
  node js/dec.mjs whatwg-mimetype < $c > ${p}_whatwg-mimetype.jl
  for v in 22 24 26; do eval n=\$N$v
    $n js/dec.mjs node-util < $c > ${p}_node-util-$v.jl; $n js/dec.mjs undici-blob < $c > ${p}_undici-blob-node$v.jl; done
  for u in 6 7; do UNDICI_PKG=$W/js/node_modules/undici$u/index.js node js/dec-undici-pkg.mjs < $c > ${p}_undici-pkg-$u.jl; done
done
L="whatwg-mimetype node-util-22 node-util-24 node-util-26"
U="undici-blob-node22 undici-blob-node24 undici-blob-node26 undici-pkg-6 undici-pkg-7"
echo "== WPT MIME type cases: parse and serialize"; python3 -I tools/score.py wpt.jl w1 $L
echo "== Generated strings: parse and serialize"; python3 -I tools/score.py gen.jl g1 $L
echo "== fetch Blob type (extract a MIME type), WPT cases"; python3 -I tools/classify_undici.py wpt.jl $(for u in $U; do echo w1_$u.jl; done) --show 3
echo "== fetch Blob type, generated strings"; python3 -I tools/classify_undici.py gen.jl $(for u in $U; do echo g1_$u.jl; done) --show 3
for v in 22 24 26; do eval n=\$N$v; echo "== WPT fetch/content-type through Request and Response, Node $v"
  $n js/fetch-content-type-wpt.mjs src/wpt/fetch/content-type/resources/content-types.json; done
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun Node 22's and undici 7's parsers with my patches."; exit 0; }
fetch_at node https://github.com/nodejs/node.git v22.23.5 /lib/internal/mime.js /test/parallel/test-mime-api.js \
  /test/parallel/test-mime-whatwg.js /test/fixtures/mime-whatwg.js /test/fixtures/mime-whatwg-generated.js
mkdir -p n22 && cp src/node/lib/internal/mime.js n22/mime.before.js
cp src/node/test/fixtures/mime-whatwg*.js n22/ && cp src/node/test/parallel/test-mime-*.js n22/
(cd src/node && git apply $HERE/fixes/node-v22-mime-unclosed-quote-trailing-whitespace.patch)
cp src/node/lib/internal/mime.js n22/mime.after.js && cp src/node/test/parallel/test-mime-trailing-whitespace.js n22/
(cd src/node && git checkout -q -f FETCH_HEAD && git clean -qfd)
T="n22/test-mime-api.js n22/test-mime-whatwg.js n22/test-mime-trailing-whitespace.js"
echo "== Node v22.23.5 MIME tests (with my new test) on the unpatched parser"; node node22/run-tests.cjs n22/mime.before.js n22 $T || true
echo "== the same with my patch"; node node22/run-tests.cjs n22/mime.after.js n22 $T
for f in wpt:w1 gen:g1; do node node22/dec.cjs n22/mime.after.js < ${f%%:*}.jl > ${f##*:}_node22-patched.jl; done
python3 -I tools/score.py wpt.jl w1 node-util-22 node22-patched; python3 -I tools/score.py gen.jl g1 node-util-22 node22-patched
fetch_at undici https://github.com/nodejs/undici.git v7.30.5 /lib/ /test/fetch/data-uri.js \
  /test/infra/collect-a-sequence-of-code-points.js /index.js /package.json /index-fetch.js /types/
UT="test/fetch/data-uri.js test/infra/collect-a-sequence-of-code-points.js"
(cd src/undici && git apply --include='test/*' $HERE/fixes/undici-v7-backport-of-5812-mime-parsing.patch
  echo "== undici v7.30.5 own MIME tests plus my backport test, unpatched"; node --test $UT test/fetch/mime-backport-5812.js 2>&1 | grep -E "^# (tests|pass|fail)" || true
  git apply --include='lib/*' $HERE/fixes/undici-v7-backport-of-5812-mime-parsing.patch
  echo "== the same with the backport"; node --test $UT test/fetch/mime-backport-5812.js 2>&1 | grep -E "^# (tests|pass|fail)")
for f in wpt:w1 gen:g1; do UNDICI_PKG=$W/src/undici/index.js node js/dec-undici-pkg.mjs < ${f%%:*}.jl > ${f##*:}_undici-7-patched.jl; done
python3 -I tools/classify_undici.py wpt.jl w1_undici-pkg-7.jl w1_undici-7-patched.jl
python3 -I tools/classify_undici.py gen.jl g1_undici-pkg-7.jl g1_undici-7-patched.jl
(cd src/undici && git checkout -q -f FETCH_HEAD && git clean -qfd)
