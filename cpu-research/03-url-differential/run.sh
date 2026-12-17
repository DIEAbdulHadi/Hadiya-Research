#!/bin/sh
# One command: build the four URL decoders, fetch the web-platform-tests URL
# cases, generate N mutated cases (default 100000, seed 1) and compare.
# Needs: cargo, node + npm, python3 with pip.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); cd "$HERE"; N=${N:-100000}; SEED=${SEED:-1}
mkdir -p work
(cd decoders/rust && cargo build -q --release)
(cd decoders/js && npm install -q --no-audit --no-fund)
python3 -m pip install -q --target work/pylib ada-url
curl -sfLo work/urltestdata.json https://raw.githubusercontent.com/web-platform-tests/wpt/master/url/resources/urltestdata.json
python3 -I -c "import json;[print(json.dumps({'i':x['input'],'b':x.get('base')})) for x in json.load(open('work/urltestdata.json')) if isinstance(x,dict)]" > work/wpt.jl
python3 -I tools/gen.py $SEED $N > work/generated.jl
python3 -I tools/diffurl.py work/wpt.jl work/result-wpt.json
python3 -I tools/diffurl.py work/generated.jl work/result-generated.json
