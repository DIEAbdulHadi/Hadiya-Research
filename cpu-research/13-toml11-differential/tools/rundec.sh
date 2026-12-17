#!/bin/sh
# Run every TOML decoder on a list of paths. Usage: rundec.sh LIST OUTPREFIX  (run from the work dir)
# Patched copies: TOMLKIT_SRC (a checkout), SMOL_SRC, JSTOML_SRC, ESLINT_SRC (a TypeScript entry point; set
# JSFLAGS to the flags in run.sh), TOMLC17_DRIVER.
L=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
venv/bin/python -I py/dec.py tomli < $L > ${P}_tomli.jl &
venv/bin/python -I py/dec.py tomlkit < $L > ${P}_tomlkit.jl &
venv/bin/python -I py/dec.py rtoml < $L > ${P}_rtoml.jl &
(cd js && node $JSFLAGS dec.mjs jstoml < $L > ${P}_js-toml.jl) &
(cd js && node $JSFLAGS dec.mjs eslint < $L > ${P}_toml-eslint-parser.jl) &
(cd js && node $JSFLAGS dec.mjs smol < $L > ${P}_smol-toml.jl) &
go/tomldec burntsushi < $L > ${P}_burntsushi.jl &
go/tomldec gotoml < $L > ${P}_go-toml.jl &
rust/target/release/tomldec < $L > ${P}_rust-toml.jl &
python3 -I tools/runcmd.py ${TOMLC17_DRIVER:-src/tomlc17/test/stdtest/driver} < $L > ${P}_tomlc17.jl &
wait
