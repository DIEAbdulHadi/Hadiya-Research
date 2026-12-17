#!/bin/sh
# Run every form-encoding parser on a cases file. Usage: run.sh CASES OUTPREFIX (from the work dir)
C=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
python3 -I py/dec.py < $C > ${P}_python.jl &
for w in node-usp whatwg-url query-string fast-querystring qs node-querystring; do (cd js && node dec.mjs $w < $C > ${P}_$w.jl) & done
go/qsdec < $C > ${P}_go.jl &
rust/target/release/qsdec < $C > ${P}_rust-form_urlencoded.jl &
for w in uri rack; do GEM_HOME=$PWD/rb/gems GEM_PATH=$PWD/rb/gems ruby rb/dec.rb $w < $C > ${P}_ruby-$w.jl & done
wait
