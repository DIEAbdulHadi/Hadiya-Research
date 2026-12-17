# Compare every parser with the expected records (valid and empty-line files) and with each other (broken files).
# Usage: compare.py PREFIX [LIB ...]
import sys, json, collections, os
LIBS = ["python-csv", "papaparse", "csv-parse", "d3-dsv", "csv-parser", "go-csv", "rust-csv", "ruby-csv"]
pre = sys.argv[1]; libs = sys.argv[2:] or LIBS
def load(p): return {r["f"]: r for r in map(json.loads, open(p, encoding="utf-8"))}
res = {k: load(f"{pre}_{k}.jl") for k in libs}
files = sorted(res[libs[0]]); exp = {f: json.load(open(f[:-4] + ".exp.json", encoding="utf-8")) for f in files}
cats = collections.Counter(e["cat"] for e in exp.values())
print(f"{len(files)} files: " + ", ".join(f"{k} {v}" for k, v in sorted(cats.items())))
for k in libs:
    c = collections.Counter()
    for f in files:
        e, r = exp[f], res[k][f]
        if "CRASH" in r.get("e", "") or "TIMEOUT" in r.get("e", ""): c["crash/timeout"] += 1
        if e["cat"] == "broken": c["broken: accepted" if r["ok"] else "broken: rejected"] += 1; continue
        if not r["ok"]: c[f"{e['cat']}: rejected"] += 1
        elif r["v"] != e["rows"]: c[f"{e['cat']}: wrong records"] += 1
        else: c[f"{e['cat']}: right"] += 1
    print(f"  {k:12s} " + ", ".join(f"{a} {b}" for a, b in sorted(c.items())))
