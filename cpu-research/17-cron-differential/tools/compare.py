# Compare every library with the reference. Usage: compare.py CASES PREFIX [LIB ...]
import sys, json, collections
LIBS = ["croniter", "cronsim", "cron-parser", "croner", "cron", "robfig", "gronx", "croner-rs"]
cases = [json.loads(l) for l in open(sys.argv[1])]; pre = sys.argv[2]; libs = sys.argv[3:] or LIBS
print(f"{len(cases)} cases: " + ", ".join(f"{k} {v}" for k, v in sorted(collections.Counter(c["cat"] for c in cases).items())))
for k in libs:
    res = [json.loads(l) for l in open(f"{pre}_{k}.jl")]; c = collections.Counter()
    for case, r in zip(cases, res):
        cat = case["cat"]
        if "CRASH" in r.get("e", "") or "TIMEOUT" in r.get("e", ""): c["crash"] += 1
        if cat == "invalid": c["invalid: " + ("accepted" if r["ok"] else "refused")] += 1
        elif cat == "never": c["never: " + ("gave times" if r["ok"] else "refused")] += 1
        elif not r["ok"]: c[f"{cat}: refused"] += 1
        elif r["v"] != case["next"]: c[f"{cat}: wrong"] += 1
        else: c[f"{cat}: right"] += 1
    print(f"  {k:12s} " + ", ".join(f"{a} {b}" for a, b in sorted(c.items())))
