# Compare each library with the reference.
# Usage: python3 -I diffsv.py cases.jsonl outdir
import json, os, sys, collections
cases = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
d = sys.argv[2]
ref = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(d, "ref.jsonl"))}
res = {}
for f in sorted(os.listdir(d)):
    if f.endswith(".jsonl") and f != "ref.jsonl":
        res[f[:-6]] = {json.loads(l)["id"]: json.loads(l) for l in open(os.path.join(d, f))}
report = {}
for n, out in res.items():
    c = collections.Counter(); ex = collections.defaultdict(list)
    for i, case in cases.items():
        r, o = ref[i], out[i]
        if "err" in o:
            k = "error/panic"
        elif case["op"] == "parse":
            if r["ok"] and not o["ok"]: k = "parse: refuses valid"
            elif o["ok"] and not r["ok"]: k = "parse: accepts invalid"
            elif r["ok"] and o.get("norm") != r["norm"]: k = "parse: different parts"
            else: continue
        else:
            if r["c"] is None and o.get("c") is None: continue
            if r["c"] is None or o.get("c") is None: k = "compare: one side not comparable"
            elif o["c"] != r["c"]: k = "compare: different order"
            else: continue
        c[k] += 1
        if len(ex[k]) < 8: ex[k].append(case)
    report[n] = (c, ex)
    print("== %-14s %s" % (n, dict(c)))
json.dump({n: {k: v for k, v in report[n][1].items()} for n in report}, open(os.path.join(d, "..", "examples.json"), "w"), indent=0)
