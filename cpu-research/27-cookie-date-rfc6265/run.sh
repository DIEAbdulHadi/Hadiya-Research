#!/bin/sh
# One command: compare three cookie-date parsers with the RFC 6265 section 5.1.1 reference (tools/ref.py) on N
# generated cookie-date strings (default 20,000, SEED 1): tough-cookie 6.1.1 (parseDate, the RFC 6265 algorithm),
# Python http.cookiejar.http2time, and Go net/http's Set-Cookie Expires parsing.
# Needs Node 18+ with npm, Python 3.10+, Go 1.21+.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd js && npm install -q --no-audit --no-fund)
(cd go && go build -o ck .)
python3 -I tools/gen.py gen.jl ${N:-20000} ${SEED:-1}
node js/dec.mjs < gen.jl > g1_tough-cookie.jl
python3 -I py/dec.py < gen.jl > g1_python.jl
go/ck < gen.jl > g1_go.jl
python3 -I tools/score.py gen.jl tough-cookie python go
