# For one-pattern cases: list the patterns behind each library's wrong answers.
# Usage: python3 -I causes.py cases.jsonl ref.jsonl out.jsonl [TOP]
import json, sys, collections
cases = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
ref = {json.loads(l)["id"]: json.loads(l)["ignored"] for l in open(sys.argv[2])}
out = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[3])}
top = int(sys.argv[4]) if len(sys.argv) > 4 else 30
by = collections.defaultdict(list); refused = collections.Counter()
for i, want in ref.items():
    c = cases[i]; o = out[i]
    if "ignored" not in o: refused[repr(c["lines"][0])] += 1; continue
    for e, w, g in zip(c["paths"], want, o["ignored"]):
        if w != g: by[c["lines"][0]].append((e["p"] + ("/" if e["dir"] else ""), w))
items = sorted(by.items(), key=lambda kv: -len(kv[1]))
print("distinct patterns with wrong answers:", len(items), "| whole file refused:", sum(refused.values()))
for pat, ex in items[:top]:
    p, w = ex[0]
    print("%4d  %-22r e.g. %-24r git %s" % (len(ex), pat, p, "ignores" if w else "keeps"))
if refused: print("refused, top:", refused.most_common(6))
