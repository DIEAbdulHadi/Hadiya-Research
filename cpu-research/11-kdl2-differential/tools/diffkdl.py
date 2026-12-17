# Compare the seven decoders file by file. Writes every disagreement to OUT (JSON) and prints a summary.
# Usage: diffkdl.py OUT PREFIX   (reads PREFIX_<lib>.jl)
import sys, os, json, collections, glob
sys.path.insert(0, os.path.dirname(__file__)); import norm
out, pre = sys.argv[1], sys.argv[2]
LIBS = ["kdl-rs", "kdl-py", "ckdl", "kdljs", "bgotink", "gokdl2", "kdl-rb"]
res = {k: norm.load(f"{pre}_{k}.jl") for k in LIBS}
files = sorted(res["kdl-py"])
acc_dis, val_dis, panics = [], [], collections.Counter()
for f in files:
    rs = {k: res[k][f] for k in LIBS}
    for k, r in rs.items():
        if r.get("panic"): panics[k] += 1
    acc = [k for k in LIBS if rs[k]["ok"]]
    if 0 < len(acc) < len(LIBS):
        acc_dis.append({"f": f, "accept": acc, "reject": [k for k in LIBS if k not in acc],
                        "errs": {k: rs[k]["e"][:120] for k in LIBS if k not in acc}})
    if len(acc) >= 2:
        groups = collections.defaultdict(list)
        for k in acc: groups[json.dumps(norm.doc(rs[k]), ensure_ascii=False)].append(k)
        if len(groups) > 1:
            val_dis.append({"f": f, "groups": sorted(groups.values(), key=len, reverse=True)})
json.dump({"accept_disagree": acc_dis, "value_disagree": val_dis, "panics": panics}, open(out, "w"), ensure_ascii=False)
n_ok = sum(all(res[k][f]["ok"] for k in LIBS) for f in files)
print(f"{len(files)} documents: all accept {n_ok}, all reject {sum(not any(res[k][f]['ok'] for k in LIBS) for f in files)}, "
      f"accept/reject split {len(acc_dis)}, accepted but values differ {len(val_dis)}")
print("crashes:", dict(panics))
alone_acc = collections.Counter(d["accept"][0] for d in acc_dis if len(d["accept"]) == 1)
alone_rej = collections.Counter(d["reject"][0] for d in acc_dis if len(d["reject"]) == 1)
alone_val = collections.Counter(d["groups"][-1][0] for d in val_dis if len(d["groups"][-1]) == 1)
for k in LIBS:
    print(f"  {k:8s} alone accepting {alone_acc[k]:5d}  alone rejecting {alone_rej[k]:5d}  alone on value {alone_val[k]:5d}")
