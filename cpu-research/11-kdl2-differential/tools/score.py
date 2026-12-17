# Score each decoder on the official KDL test suite.
# A _fail input passes when rejected. A valid input passes when the decoder's result equals the
# reference: the model of the matching expected_kdl file, agreed by most decoders.
# Usage: score.py SUITE_DIR name=results.jl ... (inputs and expected files in the same .jl)
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import norm
suite = sys.argv[1]
libs = dict(a.split("=", 1) for a in sys.argv[2:])
res = {k: norm.load(v) for k, v in libs.items()}
inp = os.path.join(suite, "input"); exp = os.path.join(suite, "expected_kdl")
names = sorted(os.listdir(inp))
fails_out = collections.defaultdict(list)
ref_issues = []
score = collections.Counter(); total = 0
for nm in names:
    fi = os.path.join(inp, nm)
    if nm.endswith("_fail.kdl"):
        total += 1
        for k in libs:
            if not res[k][fi]["ok"]: score[k] += 1
            else: fails_out[k].append((nm, "accepted invalid"))
        continue
    fe = os.path.join(exp, nm)
    if not os.path.exists(fe): ref_issues.append((nm, "no expected file")); continue
    total += 1
    votes = collections.Counter(norm.doc(res[k][fe]) for k in libs if res[k][fe]["ok"])
    ref, n = votes.most_common(1)[0]
    if n < len(libs): ref_issues.append((nm, f"expected file read {len(votes)} ways; majority {n}/{len(libs)}"))
    for k in libs:
        r = res[k][fi]
        if not r["ok"]: fails_out[k].append((nm, "rejected valid: " + r["e"][:90]))
        elif norm.doc(r) != ref: fails_out[k].append((nm, "wrong value"))
        else: score[k] += 1
print(f"Official suite: {total} scored tests ({sum(n.endswith('_fail.kdl') for n in names)} must fail)")
for k in sorted(libs, key=lambda k: -score[k]):
    print(f"  {k:10s} {score[k]}/{total}")
for k in sorted(libs):
    if fails_out[k]:
        print(f"\n{k} failures:")
        for nm, why in fails_out[k]: print(f"  {nm}: {why}")
if ref_issues:
    print("\nReference notes:")
    for x in ref_issues: print(" ", *x)
