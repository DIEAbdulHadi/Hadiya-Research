#!/bin/sh
# One command: score eleven media type parsers against tools/ref.py (RFC 9110 section 8.3.1) on N generated strings
# (default 30,000, SEED 1), and name each difference (tools/explain.py). Parsers: content-type 3.1.1 (Express 5) and
# 1.0.5 (Express 4) and media-typer 0.3.0 (JS); Go's mime.ParseMediaType; the Rust crates mime 0.3.17 and mediatype
# 0.20.0; and Python's email.message (compat32), email.policy.default, Werkzeug, Django and requests.
# Needs Node 18+ with npm, Go 1.21+, cargo, Python 3.10+ with venv, and git.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o mtdec .)
(cd rust && cargo build -q --release)
[ -d venv ] || python3 -m venv venv; venv/bin/pip -q install -r py/requirements.txt
python3 -I tools/gen.py gen.jl ${N:-30000} ${SEED:-1}
node js/dec.mjs content-type-3 < gen.jl > g1_content-type-3.jl
node js/dec.mjs content-type-1 < gen.jl > g1_content-type-1.jl
node js/dec.mjs media-typer-0.3 < gen.jl > g1_media-typer-0.3.jl
go/mtdec < gen.jl > g1_go-mime.jl
rust/target/release/mtdec mime < gen.jl > g1_rust-mime.jl
rust/target/release/mtdec mediatype < gen.jl > g1_rust-mediatype.jl
for l in email-message email-policy werkzeug django requests; do venv/bin/python -I py/dec.py $l < gen.jl > g1_$l.jl; done
L="content-type-3 content-type-1 media-typer-0.3 go-mime rust-mime rust-mediatype email-message email-policy werkzeug django requests"
echo "== Scores (valid cases with a repeated name or an RFC 2231 \"*\" name are not scored)"; python3 -I tools/score.py gen.jl g1 $L
echo; echo "== What each difference is"
for l in go-mime rust-mime rust-mediatype content-type-1 media-typer-0.3 email-policy email-message django requests; do python3 -I tools/explain.py gen.jl g1 $l; echo; done
