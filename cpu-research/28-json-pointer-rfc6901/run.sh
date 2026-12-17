#!/usr/bin/env bash
# One-command repro for study 28 (JSON Pointer, RFC 6901).
# Regenerates the case set, runs all six decoders, scores them against the strict
# reference, and proves the janl-jsonpointer fix (before vs after) on scalar roots.
# Needs: python3, node+npm, go, cargo, ruby+gem.  N and SEED override the defaults.
set -euo pipefail
cd "$(dirname "$0")"
N="${N:-20000}"; SEED="${SEED:-1}"; W=work
rm -rf "$W"; mkdir -p "$W"

python3 -I tools/gen.py "$N" "$SEED" "$W" >/dev/null
python3 -I tools/ref.py < "$W/cases.jl" > "$W/r_ref.jl"

# JS: install the real package, run stock and patched
( cd decoders/js && npm install -q --no-audit --no-fund jsonpointer json-pointer >/dev/null 2>&1 )
node decoders/js/dec.mjs janl   < "$W/cases.jl" > "$W/r_jsjanl.jl"
node decoders/js/dec.mjs manuel < "$W/cases.jl" > "$W/r_jsmanuel.jl"
# patched janl: copy the fixed file in beside the installed package and point the fixed decoder at it
cp fixes/jsonpointer.fixed.js "$W/jsonpointer.fixed.js"
JPFIXED="$PWD/$W/jsonpointer.fixed.js" node --input-type=module -e '
  import fs from "node:fs";
  const m=await import(process.env.JPFIXED); const get=(m.default&&m.default.get)||m.get;
  const out=[]; for(const l of fs.readFileSync("'"$W"'/cases.jl","utf8").split("\n")){ if(!l.trim())continue;
    const c=JSON.parse(l); const r={f:c.f}; try{const v=get(c.doc,c.ptr); if(v===undefined){r.ok=false;r.e="undefined";}else{r.ok=true;r.v=v;}}catch(e){r.ok=false;r.e=e.constructor.name;} out.push(JSON.stringify(r)); }
  fs.writeFileSync("'"$W"'/r_jsjanl_fixed.jl",out.join("\n")+"\n");'

# Python
python3 -m venv "$W/venv" >/dev/null 2>&1; "$W/venv/bin/pip" install -q jsonpointer >/dev/null 2>&1
"$W/venv/bin/python" decoders/py/dec.py < "$W/cases.jl" > "$W/r_py.jl"

# Go
( cd decoders/go && go build -o "$OLDPWD/$W/go_jptr" . >/dev/null 2>&1 ) || ( cd decoders/go && GOFLAGS=-mod=mod go build -o "$OLDPWD/$W/go_jptr" . )
"$W/go_jptr" < "$W/cases.jl" > "$W/r_go.jl"

# Rust
( cd decoders/rust && cargo build -q --release ) ; decoders/rust/target/release/jptr < "$W/cases.jl" > "$W/r_rust.jl"

# Ruby
( cd decoders/rb && GEM_HOME="$OLDPWD/$W/gems" GEM_PATH="$OLDPWD/$W/gems" gem install -q hana >/dev/null 2>&1 )
GEM_HOME="$PWD/$W/gems" GEM_PATH="$PWD/$W/gems" ruby decoders/rb/dec.rb < "$W/cases.jl" > "$W/r_rb.jl"

echo "================ SCORE (null-aware, vs strict RFC 6901 reference) ================"
python3 -I tools/score.py "$W/r_ref.jl" "$W/cases.jl" \
  "$W/r_jsjanl.jl" "$W/r_jsjanl_fixed.jl" "$W/r_rust.jl" "$W/r_py.jl" "$W/r_jsmanuel.jl" "$W/r_go.jl" "$W/r_rb.jl"

echo; echo "================ FOCUSED: janl before vs after on scalar-root whole-document pointer ================"
FIX="$PWD/fixes/jsonpointer.fixed.js" node -e '
  const stock=require("'"$PWD"'/decoders/js/node_modules/jsonpointer");
  const fm=require(process.env.FIX); const fixed=fm.get||(fm.default&&fm.default.get);
  for (const d of ["s",3.5,true,"🙂",{"a":1},[1,2],null]) {
    let a,b; try{a=JSON.stringify(stock.get(d,""));}catch(e){a="THREW "+e.message;} try{b=JSON.stringify(fixed(d,""));}catch(e){b="THREW "+e.message;}
    console.log("doc="+JSON.stringify(d).padEnd(9)+"  stock get(d,\"\")="+String(a).padEnd(22)+"  fixed="+b);
  }'
