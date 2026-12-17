#!/bin/sh
# One command: build nine RFC 6570 URI template libraries at the versions I tested (Python uritemplate and
# uri-template, JS url-template, uri-templates and uritemplate, Go yosida95/uritemplate and jtacoma/uritemplates,
# Rust iri-string, Ruby addressable), score them on the official uritemplate-test suite (270 cases) and on N generated
# templates (default 20,000, SEED 1) against tools/ref.py, and name each difference (tools/explain.py).
# FIXED=1 also clones iri-string at b8d319c, runs its own tests/template.rs before and after
# fixes/iri-string-named-explode-and-varnames.patch (through decoders/itest, so that its development dependencies
# are not needed) and rescores it.
# Needs Python 3.10+, Node 22+ with npm, Go 1.24+, cargo, Ruby 3 with gem, and git.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W/src && cd $W
cp -r $HERE/decoders/* $HERE/tools .
[ -d venv ] || python3 -m venv venv; venv/bin/pip -q install -r py/requirements.txt
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o utdec .) && (cd rust && cargo build -q --release)
mkdir -p rb/gems && GEM_HOME=$W/rb/gems gem install -q --no-document addressable -v 2.10.0
[ -d src/uritemplate-test ] || git clone -q https://github.com/uri-templates/uritemplate-test.git src/uritemplate-test
(cd src/uritemplate-test && git checkout -q 4171dac22aa67fc710b3f6df308a50bd08552986)
python3 -I tools/suite.py src/uritemplate-test suite.jl
python3 -I tools/gen.py gen.jl ${N:-20000} ${SEED:-1}
sh tools/run.sh suite.jl s1; sh tools/run.sh gen.jl g1
L="py-uritemplate py-uri-template js-url-template js-uri-templates js-uritemplate go-yosida95 go-jtacoma rust-iri-string rb-addressable"
echo "== Official suite"; python3 -I tools/score.py suite.jl s1 $L
echo "== Generated templates"; python3 -I tools/score.py gen.jl g1 $L
echo "== What each difference is"; for l in $L; do [ $l = js-url-template ] || python3 -I tools/explain.py gen.jl g1 $l; done
[ -n "$FIXED" ] || { echo "Set FIXED=1 to rerun iri-string with my patch."; exit 0; }
[ -d src/iri-string ] || git clone -q https://github.com/lo48576/iri-string.git src/iri-string
(cd src/iri-string && git checkout -q -f b8d319c1e22da9a048ebc94239f0f5b04e0b00e6)
it() { rm -rf itest/tests && mkdir -p itest/tests && cp -r src/iri-string/tests/utils itest/tests/ && cp $1 itest/tests/template.rs && (cd itest && cargo test -q --test template 2>&1 | grep -E "test result|FAILED|left:|right:"); }
(cd src/iri-string && git apply $HERE/fixes/iri-string-named-explode-and-varnames.patch && cp tests/template.rs $W/template-patched.rs && git checkout -q -- src)
echo "== iri-string's tests/template.rs (with my new test) on the unpatched code"; it template-patched.rs || true
(cd src/iri-string && git apply --include='src/*' $HERE/fixes/iri-string-named-explode-and-varnames.patch)
echo "== the same with my patch"; it template-patched.rs
(cd rust-main && cargo build -q --release)
for f in suite:s1 gen:g1; do rust-main/target/release/utdec < ${f%%:*}.jl > ${f##*:}_rust-iri-string-fixed.jl; done
python3 -I tools/score.py suite.jl s1 rust-iri-string rust-iri-string-fixed; python3 -I tools/score.py gen.jl g1 rust-iri-string rust-iri-string-fixed
python3 -I tools/explain.py gen.jl g1 rust-iri-string-fixed
