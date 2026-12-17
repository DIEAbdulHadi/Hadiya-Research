# Compare the TOML decoders file by file. Two results agree under the rules in norm.py.
# For each library: "alone accepting" / "alone rejecting" = it is the only one on its side; "alone on value" = every
# other library that accepted agrees with every other, and this one disagrees with all of them.
# Usage: difftoml.py OUT PREFIX [lib ...]
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
LIBS = ["tomli", "tomlkit", "rtoml", "js-toml", "toml-eslint-parser", "smol-toml", "burntsushi", "go-toml", "rust-toml", "tomlc17"]
out, pre = sys.argv[1], sys.argv[2]
libs = sys.argv[3:] or LIBS
res = {k: norm.load(f"{pre}_{k}.jl") for k in libs}
files = sorted(res[libs[0]])
alone = {k: collections.Counter() for k in libs}; recs = []; split = vsplit = allacc = allrej = 0; crashes = collections.Counter()
for f in files:
    rs = {k: res[k][f] for k in libs}
    for k in libs:
        if rs[k].get("panic"): crashes[k] += 1
    acc = [k for k in libs if rs[k]["ok"]]; rej = [k for k in libs if not rs[k]["ok"]]
    rec = None
    if acc and rej:
        split += 1; rec = {"f": f, "accept": acc, "reject": rej}
        if len(acc) == 1: alone[acc[0]]["accepting"] += 1
        if len(rej) == 1: alone[rej[0]]["rejecting"] += 1
    elif acc: allacc += 1
    else: allrej += 1
    if len(acc) >= 3:
        odd = [k for k in acc if all(not norm.agree(rs[k], k, rs[o], o) for o in acc if o != k)
               and all(norm.agree(rs[a], a, rs[b], b) for a in acc for b in acc if a != k and b != k and a < b)]
        dis = any(not norm.agree(rs[a], a, rs[b], b) for a in acc for b in acc if a < b)
        if dis:
            vsplit += 1; rec = rec or {"f": f, "accept": acc, "reject": rej}; rec["value_odd"] = odd
            for k in odd: alone[k]["value"] += 1
    if rec: rec["errs"] = {k: rs[k].get("e", "")[:150] for k in rej}; recs.append(rec)
json.dump(recs, open(out, "w"), indent=0)
print(f"{len(files)} documents: all accept {allacc}, all reject {allrej}, accept/reject split {split}, accepted but values differ {vsplit}")
print("crashes:", dict(crashes))
for k in libs:
    a = alone[k]; print(f"  {k:20s} alone accepting {a['accepting']:5d}  alone rejecting {a['rejecting']:5d}  alone on value {a['value']:5d}")
