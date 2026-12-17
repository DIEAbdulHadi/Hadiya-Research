#!/bin/sh
# One command: score content-negotiation libraries against tools/ref.py (RFC 9110 section 12.5.1, media-type
# negotiation) on N generated (Accept header, offers) pairs (default 20,000, SEED 1). Scored: negotiator 1.1.0 (the
# engine behind Express req.accepts) and, in Python, WebOb 1.8.11 and Werkzeug 3.1.9 (Flask). The score is reported
# for all headers, for valid-q headers (every q a valid RFC 9110 qvalue), and for unambiguous headers (valid-q with
# no offer matched by two equally specific ranges). The accepts package (1.3.9) wraps negotiator and returns a single
# best pick, so it is run but not scored as a set.
# Needs Node 18+ with npm and Python 3.10+ with venv.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
[ -d venv ] || python3 -m venv venv; venv/bin/pip -q install -r py/requirements.txt
python3 -I tools/gen.py gen.jl ${N:-20000} ${SEED:-1}
node js/dec.mjs negotiator < gen.jl > g1_negotiator.jl
node js/dec.mjs accepts    < gen.jl > g1_accepts.jl
venv/bin/python -I py/dec.py webob    < gen.jl > g1_webob.jl
venv/bin/python -I py/dec.py werkzeug < gen.jl > g1_werkzeug.jl
echo "== Agreement with the RFC 9110 reference (right / scored)"
python3 -I tools/score.py gen.jl g1 negotiator webob werkzeug
