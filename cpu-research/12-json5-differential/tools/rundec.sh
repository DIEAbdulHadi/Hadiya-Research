#!/bin/sh
# Run every JSON5 decoder on a list of paths. Usage: rundec.sh LIST OUTPREFIX  (run from the work dir)
L=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
venv/bin/python -I py/dec.py dpranke < $L > ${P}_dpranke.jl &
venv/bin/python -I py/dec.py pyjson5 < $L > ${P}_pyjson5.jl &
${JSONFIVE_PY:-venv5/bin/python} -I py/dec.py jsonfive < $L > ${P}_json-five.jl &
(cd js && node dec.mjs json5 < $L > ${P}_json5-js.jl 2>/dev/null) &
(cd js && node dec.mjs eval < $L > ${P}_eval.jl) &
${GOJ5_BIN:-go/j5dec} < $L > ${P}_go-json5.jl &
${RSJ5_BIN:-rust/target/release/j5dec} json5 < $L > ${P}_rs-json5.jl 2>/dev/null &
${RSJ5_BIN:-rust/target/release/j5dec} serde_json5 < $L > ${P}_serde_json5.jl 2>/dev/null &
wait
