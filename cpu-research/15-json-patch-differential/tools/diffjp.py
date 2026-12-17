# Compare the JSON Patch libraries case by case. Usage: diffjp.py OUT PREFIX [lib ...]
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
LIBS = ["python-jsonpatch", "fjp", "rfc6902", "jsonjoy", "dharmafly", "bruth", "immutable", "go-jsonpatch", "rust-json-patch"]
out, pre = sys.argv[1], sys.argv[2]; libs = sys.argv[3:] or LIBS
res = {k: norm.load(f"{pre}_{k}.jl") for k in libs}; files = sorted(res[libs[0]])
alone = {k: collections.Counter() for k in libs}; recs = []; split = vsplit = 0; crashes = collections.Counter()
for f in files:
    rs = {k: res[k][f] for k in libs}
    for k in libs:
        if rs[k].get("panic"): crashes[k] += 1
    acc = [k for k in libs if rs[k]["ok"]]; rej = [k for k in libs if not rs[k]["ok"]]; rec = None
    if acc and rej:
        split += 1; rec = {"f": f, "accept": acc, "reject": rej}
        if len(acc) == 1: alone[acc[0]]["accepting"] += 1
        if len(rej) == 1: alone[rej[0]]["rejecting"] += 1
    if len(acc) >= 2:
        g = collections.defaultdict(list)
        for k in acc: g[norm.key(rs[k])].append(k)
        if len(g) > 1:
            vsplit += 1; rec = rec or {"f": f, "accept": acc, "reject": rej}; rec["groups"] = list(g.values())
            big = max(g.values(), key=len)
            for v in g.values():
                if len(v) == 1 and len(big) >= 3 and v is not big: alone[v[0]]["value"] += 1
    if rec: rec["errs"] = {k: rs[k].get("e", "")[:150] for k in rej}; recs.append(rec)
json.dump(recs, open(out, "w"))
print(f"{len(files)} cases: accept/reject split {split}, accepted but results differ {vsplit}")
print("crashes (incl. circular results):", dict(crashes))
for k in libs:
    a = alone[k]; print(f"  {k:18s} alone accepting {a['accepting']:5d}  alone rejecting {a['rejecting']:5d}  alone on value {a['value']:5d}")
