#!/bin/sh
# Run every CBOR decoder on a cases file. Usage: run.sh CASES OUTPREFIX (from the work dir)
C=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
venv/bin/python -I py/dec.py < $C > ${P}_cbor2.jl &
CBOR2_PURE=1 venv/bin/python -I py/dec.py < $C > ${P}_cbor2-pure.jl &
for w in cbor-x cbor cborg; do (cd js && node dec.mjs $w < $C > ${P}_$w.jl) & done
go/cbordec < $C > ${P}_fxamacker.jl &
for w in ciborium minicbor; do rust/target/release/cbordec $w < $C > ${P}_$w.jl & done
GEM_HOME=$PWD/rb/gems GEM_PATH=$PWD/rb/gems ruby rb/dec.rb < $C > ${P}_ruby-cbor.jl &
wait
