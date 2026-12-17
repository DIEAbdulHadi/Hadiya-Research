# For one fixed library, count the documents whose result changed between two runs and whether each change moved it
# to the answer most of the other libraries give (at least 4 of 6), or away from it.
# Usage: beforeafter.py BEFORE_PREFIX AFTER_PREFIX LIB
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
bp, ap, lib = sys.argv[1:4]
ALL = ["json5-js", "dpranke", "pyjson5", "json-five", "go-json5", "rs-json5", "serde_json5"]
after = {k: norm.load(f"{ap}_{k}.jl") for k in ALL}
before = norm.load(f"{bp}_{lib}.jl")
key = lambda r: json.dumps(norm.doc(r)) if r["ok"] else "REJECT"
c = collections.Counter()
for f, ra in after[lib].items():
    rb = before[f]
    if key(ra) == key(rb): continue
    votes = collections.Counter(key(after[o][f]) for o in ALL if o != lib)
    ref, n = votes.most_common(1)[0]
    c["no clear majority" if n < 4 else "to the majority" if key(ra) == ref else "away from the majority" if key(rb) == ref else "neither matches the majority"] += 1
print(f"{lib}: {sum(c.values())} documents changed: " + ", ".join(f"{v} {k}" for k, v in sorted(c.items())))
