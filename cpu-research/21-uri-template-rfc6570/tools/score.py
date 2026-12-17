# Score each library: a case is right when the library gives one of the acceptable expansions, or refuses a template
# the case marks invalid. "want" comes from the case (suite) or from tools/ref.py (generated cases).
# Usage: score.py CASES PREFIX LIB...   (prints per-library counts)
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); from ref import expand_ok as expand_all, TemplateError
cases = [json.loads(l) for l in open(sys.argv[1])]; pre = sys.argv[2]
for c in cases:
    if "want" not in c:
        try: c["want"] = sorted(expand_all(c["t"], c["v"]))
        except TemplateError: c["want"] = False
nv = sum(c["want"] is not False for c in cases)
print(f"{len(cases)} cases: {nv} valid, {len(cases) - nv} invalid templates")
print(f"  {'library':20s} {'right':>6s} {'wrong text':>10s} {'refused valid':>13s} {'accepted invalid':>16s} {'crash':>6s}")
for k in sys.argv[3:]:
    c = collections.Counter()
    for case, r in zip(cases, map(json.loads, open(f"{pre}_{k}.jl"))):
        if "CRASH" in r.get("e", ""): c["crash"] += 1
        if case["want"] is False: c["right" if not r["ok"] else "acc"] += 1
        elif not r["ok"]: c["ref"] += 1
        elif r["s"] in case["want"]: c["right"] += 1
        else: c["wrong"] += 1
    print(f"  {k:20s} {c['right']:6d} {c['wrong']:10d} {c['ref']:13d} {c['acc']:16d} {c['crash']:6d}")
