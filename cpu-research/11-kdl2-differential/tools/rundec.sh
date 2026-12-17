#!/bin/sh
# Run all seven decoders on a list of absolute paths. KDLRB_LIB=dir runs kdl-rb from a source tree. Usage: rundec.sh LIST OUTPREFIX  (run from the work dir)
L=$(cd "$(dirname "$1")" && pwd)/$(basename "$1"); P=$PWD/$2
venv/bin/python -I py/dec.py kdlpy < $L > ${P}_kdl-py.jl &
venv/bin/python -I py/dec.py ckdl < $L > ${P}_ckdl.jl &
(cd js && KDLJS_SRC=$KDLJS_SRC node dec.mjs kdljs < $L > ${P}_kdljs.jl) &
(cd js && node dec.mjs bgotink < $L > ${P}_bgotink.jl) &
${KDLRS_BIN:-rust/target/release/kdldec} < $L > ${P}_kdl-rs.jl 2>/dev/null &
${GOKDL_BIN:-go/kdldec} < $L > ${P}_gokdl2.jl &
GEM_HOME=$PWD/rb/gems GEM_PATH=$PWD/rb/gems:$(gem env gemdir) ruby ${KDLRB_LIB:+-I$KDLRB_LIB} rb/dec.rb < $L > ${P}_kdl-rb.jl &
wait
