# Score decoders on the official JSON5 suite (json5/json5-tests). .json and .json5 files must parse to the value
# that ECMAScript gives them (the suite's own reference: JSON.parse or eval); .js and .txt files must fail.
# Usage: score.py EVAL_RESULTS name=results.jl ...
import sys, os, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
ref = norm.load(sys.argv[1])
libs = dict(a.split("=", 1) for a in sys.argv[2:])
res = {k: norm.load(v) for k, v in libs.items()}
score = collections.Counter(); fails = collections.defaultdict(list); total = 0
for f in sorted(ref):
    ext = f.rsplit(".", 1)[1]; total += 1; name = f.split("json5-tests/")[1]
    for k in libs:
        r = res[k][f]
        if ext in ("js", "txt"):
            if r["ok"]: fails[k].append((name, "accepted invalid"))
            else: score[k] += 1
        elif not r["ok"]: fails[k].append((name, "rejected valid: " + r["e"][:80]))
        elif norm.doc(r) != norm.doc(ref[f]): fails[k].append((name, "wrong value"))
        else: score[k] += 1
print(f"Official suite: {total} tests ({sum(f.endswith(('.js', '.txt')) for f in ref)} must fail)")
for k in sorted(libs, key=lambda k: -score[k]): print(f"  {k:12s} {score[k]}/{total}")
for k in sorted(libs):
    if fails[k]:
        print(f"\n{k} failures:")
        for n, why in fails[k]: print(f"  {n}: {why}")
