#!/bin/sh
# Show every parser's verdict on each argument (one TOML document per argument).
TD=$(cd "$(dirname "$0")/.." && pwd); D=$(mktemp -d); i=0
for doc in "$@"; do i=$((i+1)); printf '%s' "$doc" > $D/$i.toml; done
ls $D/*.toml | sort -V > $D/list
for p in "rust-toml:$TD/rust/target/release/tomldec" "go-burntsushi:$TD/go/tomldec burntsushi" "go-toml-v2:$TD/go/tomldec gotoml" "js-smol-toml:node $TD/js/dec.mjs smol" "py-tomllib:python3 -I $TD/py/dec.py"; do
  n=${p%%:*}; c=${p#*:}; $c < $D/list > $D/$n.out
done
i=0; for doc in "$@"; do i=$((i+1)); printf '\n### %s\n' "$doc"
  for n in rust-toml go-burntsushi go-toml-v2 js-smol-toml py-tomllib; do
    printf '  %-14s %s\n' $n "$(grep "\"$D/$i.toml\"" $D/$n.out | python3 -I -c 'import sys,json;d=json.loads(sys.stdin.read());print("OK "+json.dumps(d["v"],ensure_ascii=False)[:90] if d["ok"] else "REJECT "+d["e"][:70])')"
  done; done
