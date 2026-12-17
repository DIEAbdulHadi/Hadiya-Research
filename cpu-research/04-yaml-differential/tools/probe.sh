#!/bin/sh
# Show every YAML parser's verdict on each argument (one document per argument).
TD=$(cd "$(dirname "$0")/.." && pwd); D=$(mktemp -d); i=0
for doc in "$@"; do i=$((i+1)); printf '%s' "$doc" > $D/$i.yaml; done
python3 -I $TD/tools/diffyaml.py $D/r.json $D >/dev/null
for n in $(seq 1 $i); do printf '\n### %s\n' "$(cat $D/$n.yaml | head -c 120)"; for p in "js-yaml(eemeli):node $TD/js/dec.mjs" "py-ruamel:env PYTHONPATH=$TD/py/lib python3 $TD/py/dec.py ruamel" "py-pyyaml:python3 $TD/py/dec.py pyyaml" "c-libyaml:python3 $TD/py/dec.py libyaml" "go-yaml.v3:$TD/go/yamldec v3" "go-goccy:$TD/go/yamldec goccy" "rust-saphyr:$TD/rust/target/release/yamldec"; do nm=${p%%:*}; c=${p#*:}; printf '  %-16s %s\n' "$nm" "$(echo $D/$n.yaml | $c | python3 -I -c 'import sys,json;d=json.loads(sys.stdin.read().split("\n")[0]);print(("OK "+json.dumps(d["v"],ensure_ascii=False)) if d["ok"] else "REJECT "+d["e"])' | cut -c1-110)"; done; done
