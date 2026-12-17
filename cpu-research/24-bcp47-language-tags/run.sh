#!/bin/sh
# One command: score eight BCP 47 (RFC 5646) language-tag parsers for well-formedness against tools/ref.py on N
# generated tags (default 30,000, SEED 1). JS: bcp47 1.1.2 and language-tags 2.1.0 (before and after my fix, copies
# in decoders/js/language-tags-before and -after); Python: langcodes 3.5.1; Go: golang.org/x/text/language; Rust:
# language-tags 0.3.2. (bcp-47 3.0.1 is a fully forgiving parser that reports no ill-formedness, and Babel is a
# CLDR validity check, so neither is scored for well-formedness; both are shown for reference.)
# FIXED=1 also runs the language-tags regression test (the library's own valid()/invalid() assertions plus the
# empty-subtag cases) against the before and after copies.
# Needs Node 18+ with npm, Python 3.10+ with venv, Go 1.21+, cargo, git.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o ltdec .)
(cd rust && cargo build -q --release)
[ -d venv ] || python3 -m venv venv; venv/bin/pip -q install -r py/requirements.txt
python3 -I tools/gen.py gen.jl ${N:-30000} ${SEED:-1}
node js/dec.mjs bcp47 < gen.jl > g1_bcp47.jl
node js/dec.mjs language-tags-before < gen.jl > g1_language-tags-before.jl
node js/dec.mjs language-tags-after  < gen.jl > g1_language-tags-after.jl
venv/bin/python -I py/dec.py langcodes < gen.jl > g1_langcodes.jl
go/ltdec < gen.jl | python3 -I -c "import sys,json;[print(json.dumps({'i':d['i'],'accept':bool(d.get('ok')) or bool(d.get('wellformed'))})) for d in map(json.loads,sys.stdin)]" > g1_go-xtext.jl
rust/target/release/ltdec language-tags < gen.jl | python3 -I -c "import sys,json;[print(json.dumps({'i':d['i'],'accept':bool(d.get('wf'))})) for d in map(json.loads,sys.stdin)]" > g1_rust-language-tags.jl
echo "== Well-formedness against the RFC 5646 reference"
echo "   (language-tags .valid() is a registry-validity check, so its 'rejects well-formed' column counts tags with"
echo "    unregistered subtags, not a fault; read its 'accepts malformed' column for the bug and the fix.)"
python3 -I tools/score.py gen.jl g1 bcp47 rust-language-tags langcodes go-xtext language-tags-before language-tags-after
[ -n "$FIXED" ] || { echo "Set FIXED=1 to run the language-tags regression test before and after the fix."; exit 0; }
echo "== language-tags regression, unpatched"; node js/regression.mjs before
echo "== language-tags regression, patched";   node js/regression.mjs after
