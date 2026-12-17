#!/bin/sh
# Run every cron library on a cases file. Usage: run.sh CASES OUTPREFIX (from the work dir)
C=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
for w in croniter cronsim; do venv/bin/python -I py/dec.py $w < $C > ${P}_$w.jl & done
for w in cron-parser croner cron; do (cd js && node dec.mjs $w < $C > ${P}_$w.jl) & done
for w in robfig gronx; do go/crondec $w < $C > ${P}_$w.jl & done
rust/target/release/crondec < $C > ${P}_croner-rs.jl &
wait
