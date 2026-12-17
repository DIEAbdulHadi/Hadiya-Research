#!/bin/sh
# Run every CSV parser on a list of files. Usage: rundec.sh LIST OUTPREFIX (from the work dir)
L=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
python3 -I py/dec.py < $L > ${P}_python-csv.jl &
for w in papaparse csv-parse d3-dsv csv-parser; do (cd js && node dec.mjs $w < $L > ${P}_$w.jl) & done
go-read/csvdec < $L > ${P}_go-csv.jl &
rust-read/target/release/csvdec < $L > ${P}_rust-csv.jl &
GEM_HOME=$PWD/rb/gems GEM_PATH=$PWD/rb/gems ruby rb/dec.rb < $L > ${P}_ruby-csv.jl &
wait
