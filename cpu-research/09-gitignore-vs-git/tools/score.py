# Compare each library's answers with git's, path by path.
# Usage: python3 -I score.py cases.jsonl ref.jsonl lib1=out1.jsonl lib2=out2.jsonl ...
import json, sys, collections
cases = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
ref = {json.loads(l)["id"]: json.loads(l)["ignored"] for l in open(sys.argv[2])}
npaths = sum(len(v) for v in ref.values())
print("cases %d, paths %d, git ignores %d" % (len(ref), npaths, sum(sum(v) for v in ref.values())))
for arg in sys.argv[3:]:
    name, f = arg.split("=", 1)
    out = {json.loads(l)["id"]: json.loads(l) for l in open(f)}
    err = wrong_cases = fp = fn = 0
    for i, want in ref.items():
        o = out[i]
        if "ignored" not in o: err += 1; continue
        got = o["ignored"]; bad = False
        for w, g in zip(want, got):
            if w != g:
                bad = True
                if g: fp += 1
                else: fn += 1
        wrong_cases += bad
    print("%-10s cases wrong %5d | whole file refused %4d | paths ignored but git keeps %5d | paths kept but git ignores %5d" % (name, wrong_cases, err, fp, fn))
