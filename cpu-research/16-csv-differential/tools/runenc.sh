#!/bin/sh
# Run every CSV writer on a list of tables. Usage: runenc.sh LIST OUTPREFIX (from the work dir)
L=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
python3 -I py/enc.py < $L > ${P}_python-csv.jl &
for w in papaparse csv-stringify d3-dsv; do (cd js && node enc.mjs $w < $L > ${P}_$w.jl) & done
go-write/csvenc < $L > ${P}_go-csv.jl &
rust-write/target/release/csvenc < $L > ${P}_rust-csv.jl &
GEM_HOME=$PWD/rb/gems GEM_PATH=$PWD/rb/gems ruby rb/enc.rb < $L > ${P}_ruby-csv.jl &
wait
