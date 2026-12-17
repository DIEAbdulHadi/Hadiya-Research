# Compare every parser with the WHATWG reference. Pair lists are compared exactly; libraries that return an object
# are compared as name -> list of values (order of names ignored). Usage: compare.py CASES PREFIX [LIB ...]
import sys, json, collections
LIBS = ["node-usp", "whatwg-url", "rust-form_urlencoded", "python", "go", "ruby-uri", "ruby-rack", "query-string", "fast-querystring", "qs", "node-querystring"]
cases = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]; pre = sys.argv[2]; libs = sys.argv[3:] or LIBS
def mm(pairs):
    m = {}
    for n, v in pairs: m.setdefault(n, []).append(v)
    return m
print(f"{len(cases)} cases: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(c['cat'] for c in cases).items())))
for k in libs:
    c = collections.Counter()
    for case, r in zip(cases, map(json.loads, open(f"{pre}_{k}.jl", encoding="utf-8"))):
        cat = case["cat"]
        if not r["ok"]: c[f"{cat}: refused"] += 1; continue
        ok = r["pairs"] == case["pairs"] if "pairs" in r else r["map"] == mm(case["pairs"])
        c[f"{cat}: {'right' if ok else 'wrong'}"] += 1
    print(f"  {k:22s} " + ", ".join(f"{a} {b}" for a, b in sorted(c.items())))
