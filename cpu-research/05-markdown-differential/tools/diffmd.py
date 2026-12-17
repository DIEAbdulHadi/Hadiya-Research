# Compare renderers against the two reference implementations.
# A document counts when cmark and commonmark.js agree; each other renderer
# that differs from them is a candidate bug in that renderer.
# Usage: python3 -I diffmd.py DIR docs.jsonl > summary
import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from normalize import normalize
d = sys.argv[1]
docs = {}
for line in open(sys.argv[2]):
    o = json.loads(line); docs[o["id"]] = o["md"]
outs = {}
for f in sorted(os.listdir(d)):
    if f.endswith(".jsonl"):
        n = f[:-6]; outs[n] = {}
        for line in open(os.path.join(d, f)):
            o = json.loads(line); outs[n][o["id"]] = o
def norm(o):
    return normalize(o["html"]) if "html" in o else "ERR:" + o.get("err", "")
refs_agree = 0; refs_differ = []
diffs = collections.defaultdict(list); errs = collections.defaultdict(list)
for i in docs:
    a = norm(outs["cmark"][i]); b = norm(outs["commonmark"][i])
    if a != b:
        refs_differ.append(i); continue
    refs_agree += 1
    for n in outs:
        if n in ("cmark", "commonmark"): continue
        o = outs[n][i]
        if "html" not in o:
            errs[n].append(i)
        elif norm(o) != a:
            diffs[n].append(i)
print("documents:", len(docs))
print("cmark and commonmark.js agree:", refs_agree, " disagree:", len(refs_differ))
for n in sorted(outs):
    if n in ("cmark", "commonmark"): continue
    print("%-16s differs from both references on %6d, errors/panics %d" % (n, len(diffs[n]), len(errs[n])))
json.dump({"refs_differ": refs_differ, "diffs": diffs, "errs": errs}, open(os.path.join(d, "..", os.path.basename(d.rstrip("/")) + "_diff.json"), "w"))
