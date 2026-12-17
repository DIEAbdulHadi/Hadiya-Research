#!/bin/sh
# One command: score base64 decoders against the strict RFC 4648 reference (tools/ref.py) on N generated strings
# (default 20,000, SEED 1). Python base64 (validate=True), Node Buffer.from, Go encoding/base64 (StdEncoding,
# URLEncoding, their .Strict() and the Raw strict forms) and the Rust base64 crate 0.22 (standard and url, lenient
# and with decode_allow_trailing_bits(false)). The reference requires the RFC 4648 alphabet, canonical padding,
# length a multiple of four, and zero non-alphabet bits in the final character (section 3.5).
# Needs Node 18+, Go 1.21+, cargo, Python 3.10+ with venv.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); W=$HERE/work; mkdir -p $W && cd $W
cp -r $HERE/decoders/* $HERE/tools .
(cd go && go build -o b64 .)
(cd rust && cargo build -q --release)
[ -d venv ] || python3 -m venv venv
python3 -I tools/gen.py gen.jl ${N:-20000} ${SEED:-1}
venv/bin/python -I py/dec.py < gen.jl > g1_python.jl
node js/dec.mjs < gen.jl > g1_node.jl
for m in std std-strict raw-std-strict url url-strict raw-url-strict; do go/b64 $m < gen.jl > g1_go-$m.jl; done
for e in standard standard-strict url url-strict; do rust/target/release/b64 $e < gen.jl > g1_rust-$e.jl; done
# score.py opens g1_<lib>.jl in the current dir
cp g1_*.jl . 2>/dev/null || true
python3 -I tools/score.py gen.jl python:both go-std:std go-std-strict:std rust-standard:std rust-standard-strict:std go-url:url go-url-strict:url rust-url:url rust-url-strict:url node:both
