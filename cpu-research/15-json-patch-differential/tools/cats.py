# Group one library's lone results by (op of failing step guess, doc type, path shape). Usage: cats.py DIFF LIB kind
import sys, json, collections, re
d = json.load(open(sys.argv[1])); lib, kind = sys.argv[2], sys.argv[3]
def sig(c):
    ops = c["patch"] if isinstance(c.get("patch"), list) else []
    t = type(c.get("doc")).__name__
    o = ",".join(sorted(set(str(p.get("op")) if isinstance(p, dict) else "?" for p in ops)))[:30]
    paths = [p.get("path") for p in ops if isinstance(p, dict)]
    ps = "nonstr" if any(not isinstance(x, str) for x in paths) else ("noslash" if any(x and not x.startswith("/") for x in paths) else "ok")
    fr = [p.get("from") for p in ops if isinstance(p, dict) and "from" in p]
    return (t, o, ps, "from" if fr else "")
cnt = collections.Counter(); ex = {}
for x in d:
    hit = (kind == "accepting" and x["accept"] == [lib]) or (kind == "rejecting" and x["reject"] == [lib]) or (kind == "value" and any(g == [lib] for g in x.get("groups", [])))
    if not hit: continue
    c = json.load(open(x["f"])); s = sig(c); cnt[s] += 1; ex.setdefault(s, x["f"])
for s, n in cnt.most_common(12): print(n, s, open(ex[s]).read()[:150].replace("\n", " "))
