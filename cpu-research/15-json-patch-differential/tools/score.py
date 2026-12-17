# Score libraries on the json-patch-tests cases. Usage: score.py PREFIX lib...
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
pre, libs = sys.argv[1], sys.argv[2:]
res = {k: norm.load(f"{pre}_{k}.jl") for k in libs}
files = sorted(res[libs[0]]); score = collections.Counter(); fails = collections.defaultdict(list); total = 0
for f in files:
    c = json.load(open(f))
    if c.get("disabled") or c.get("no_expectation"): continue
    total += 1
    for k in libs:
        r = res[k][f]
        if r.get("panic"): fails[k].append((f, "CRASH " + r["e"][:80])); continue
        if "error" in c:
            if r["ok"]: fails[k].append((f, "accepted (should fail: " + c["error"][:60] + ")"))
            else: score[k] += 1
        elif not r["ok"]: fails[k].append((f, "rejected: " + r["e"][:80]))
        elif norm.key(r) != norm.key({"ok": True, "v": c["expected"]}): fails[k].append((f, "wrong result"))
        else: score[k] += 1
print(f"json-patch-tests: {total} enabled cases")
for k in sorted(libs, key=lambda k: -score[k]): print(f"  {k:18s} {score[k]}/{total}")
for k in sorted(libs):
    if fails[k]:
        print(f"\n{k} failures ({len(fails[k])}):")
        for f, why in fails[k]: print(f"  {os.path.basename(f)} [{json.load(open(f)).get('comment','')[:50]}]: {why}")
