#!/bin/sh
# Run every JSON Patch library on a list of case files. Usage: rundec.sh LIST OUTPREFIX (from the work dir)
L=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
venv/bin/python -I py/dec.py < $L > ${P}_python-jsonpatch.jl &
for w in fjp rfc6902 jsonjoy dharmafly bruth immutable; do (cd js && node dec.mjs $w < $L > ${P}_$w.jl) & done
go/jpdec < $L > ${P}_go-jsonpatch.jl &
rust/target/release/jpdec < $L > ${P}_rust-json-patch.jl &
wait
