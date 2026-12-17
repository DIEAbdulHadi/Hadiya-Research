#!/bin/sh
# Run every URI template library on a cases file. Usage: run.sh CASES OUTPREFIX (from the work dir)
C=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
for w in uritemplate uri-template; do venv/bin/python -I py/dec.py $w < $C > ${P}_py-$w.jl & done
for w in url-template uri-templates uritemplate; do (cd js && node dec.mjs $w < $C > ${P}_js-$w.jl) & done
for w in yosida95 jtacoma; do go/utdec $w < $C > ${P}_go-$w.jl & done
rust/target/release/utdec < $C > ${P}_rust-iri-string.jl &
GEM_HOME=$PWD/rb/gems GEM_PATH=$PWD/rb/gems ruby rb/dec.rb < $C > ${P}_rb-addressable.jl &
wait
