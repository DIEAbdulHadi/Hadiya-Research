# Show the shortest examples of each kind of disagreement for one parser. Usage: show.py CASES PREFIX LIB KIND [N]
# KIND: wrong (accepted with another value), refused (valid but refused), bad (invalid but accepted), text (not RFC 5952)
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__)); from ref import parse, canon
cases = [json.loads(l)["s"] for l in open(sys.argv[1])]; pre, lib, kind = sys.argv[2:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 12
hits = []
for s, x in zip(cases, map(json.loads, open(f"{pre}_{lib}.jl"))):
    if "%" in s: continue
    r = parse(s)
    if kind == "bad" and r is None and x["ok"]: hits.append((s, x.get("s"), x.get("b")))
    elif kind == "refused" and r is not None and not x["ok"]: hits.append((s, x.get("e"), None))
    elif kind == "wrong" and r is not None and x["ok"] and "b" in x and bytes.fromhex(x["b"]) != r and not (len(r) == 4 and bytes.fromhex(x["b"])[-4:] == r): hits.append((s, x.get("s"), canon(r)))
    elif kind == "text" and r is not None and len(r) == 16 and x["ok"] and x.get("s") not in (None, canon(r)): hits.append((s, x.get("s"), canon(r)))
def kind_of(s):
    t = s.strip()
    if t != s: return "space around"
    if t.startswith("[") and t.endswith("]"): return "brackets"
    if "/" in t: return "prefix"
    return "other"
import collections
print("  by form:", dict(collections.Counter(kind_of(h[0]) for h in hits)))
if os.environ.get("ONLY"): hits = [h for h in hits if kind_of(h[0]) == os.environ["ONLY"]]
for h in sorted(hits, key=lambda h: len(h[0]))[:n]: print(" ", json.dumps(h[0]), "->", h[1], "| ref:", h[2])
print(" ", len(hits), "in all")
