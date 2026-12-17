# Like causes.py, but first sets aside two cases where git's behaviour and its
# documentation part ways (see README), and lists what is left.
# git-bytes: git matches bytes, so ? and [..] never match one 2-byte UTF-8 character.
# git-triple-star: git reads a whole segment of 3+ asterisks as **; the docs say a plain *.
# Usage: python3 -I causes2.py cases.jsonl ref.jsonl out.jsonl [TOP]
import json, re, sys, collections
cases = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
ref = {json.loads(l)["id"]: json.loads(l)["ignored"] for l in open(sys.argv[2])}
out = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[3])}
top = int(sys.argv[4]) if len(sys.argv) > 4 else 25
def quirk(pat, path):
    if re.search(r"[^\x00-\x7f]", path) and re.search(r"[?\[]", pat): return "git-bytes"
    if "***" in pat: return "git-triple-star"
    return None
q = collections.Counter(); rest = collections.defaultdict(list); refused = 0
for i, want in ref.items():
    c = cases[i]; o = out[i]
    if "ignored" not in o: refused += 1; continue
    for e, w, g in zip(c["paths"], want, o["ignored"]):
        if w == g: continue
        k = quirk(c["lines"][0], e["p"])
        if k: q[k] += 1
        else: rest[c["lines"][0]].append((e["p"] + ("/" if e["dir"] else ""), w))
print("set aside (git differs from its own docs):", dict(q), "| whole file refused:", refused)
items = sorted(rest.items(), key=lambda kv: -len(kv[1]))
print("left: %d wrong paths, %d distinct patterns" % (sum(len(v) for v in rest.values()), len(items)))
for pat, ex in items[:top]:
    p, w = ex[0]
    print("%4d  %-22r e.g. %-24r git %s" % (len(ex), pat, p, "ignores" if w else "keeps"))
