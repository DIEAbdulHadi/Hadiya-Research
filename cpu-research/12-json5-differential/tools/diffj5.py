# Compare the JSON5 decoders file by file. Writes every disagreement to OUT (JSON) and prints a summary.
# "eval" (ECMAScript itself) is not a voter; it is shown as a second reference for values.
# Usage: diffj5.py OUT PREFIX
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
out, pre = sys.argv[1], sys.argv[2]
LIBS = ["json5-js", "dpranke", "pyjson5", "json-five", "go-json5", "rs-json5", "serde_json5"]
res = {k: norm.load(f"{pre}_{k}.jl") for k in LIBS + ["eval"]}
files = sorted(res["dpranke"])
acc_dis, val_dis, panics = [], [], collections.Counter()
for f in files:
    rs = {k: res[k][f] for k in LIBS}
    for k, r in rs.items():
        if r.get("panic"): panics[k] += 1
    acc = [k for k in LIBS if rs[k]["ok"]]
    if 0 < len(acc) < len(LIBS):
        acc_dis.append({"f": f, "accept": acc, "reject": [k for k in LIBS if k not in acc], "errs": {k: rs[k]["e"][:120] for k in LIBS if k not in acc}})
    if len(acc) >= 2:
        groups = collections.defaultdict(list)
        for k in acc: groups[json.dumps(norm.doc(rs[k]))].append(k)
        if len(groups) > 1:
            ev = res["eval"][f]
            evk = json.dumps(norm.doc(ev)) if ev["ok"] else None
            val_dis.append({"f": f, "groups": sorted(groups.values(), key=len, reverse=True),
                            "eval_agrees": [g for v, g in groups.items() if v == evk]})
json.dump({"accept_disagree": acc_dis, "value_disagree": val_dis, "panics": panics}, open(out, "w"))
print(f"{len(files)} documents: all accept {sum(all(res[k][f]['ok'] for k in LIBS) for f in files)}, all reject {sum(not any(res[k][f]['ok'] for k in LIBS) for f in files)}, accept/reject split {len(acc_dis)}, accepted but values differ {len(val_dis)}")
print("crashes:", dict(panics))
aa = collections.Counter(d["accept"][0] for d in acc_dis if len(d["accept"]) == 1)
ar = collections.Counter(d["reject"][0] for d in acc_dis if len(d["reject"]) == 1)
av = collections.Counter(d["groups"][-1][0] for d in val_dis if len(d["groups"][-1]) == 1)
for k in LIBS: print(f"  {k:12s} alone accepting {aa[k]:5d}  alone rejecting {ar[k]:5d}  alone on value {av[k]:5d}")
