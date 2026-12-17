# Before/after check for a patched library on the generated corpus.
# Counts outputs that changed and whether each change moves to (or away from)
# the answer that at least 4 of the other libraries agree on.
# Usage: python3 -I beforeafter.py before.jsonl after.jsonl results_dir lib_name
import json, os, sys, collections
from decimal import Decimal
def L(p):
    return {json.loads(l)["id"]: json.loads(l, parse_float=Decimal, parse_int=Decimal) for l in open(p)}
def canon(v):
    if isinstance(v, bool) or v is None: return v
    if isinstance(v, Decimal): return ("n", str(v.normalize()) if v != 0 else "0")
    if isinstance(v, list): return ("a", tuple(canon(x) for x in v))
    if isinstance(v, dict): return ("o", tuple(sorted((k, canon(x)) for k, x in v.items())))
    return v
def key(o):
    return "INVALID" if "values" not in o else repr(sorted((canon(x) for x in o["values"]), key=repr))
b, a = L(sys.argv[1]), L(sys.argv[2]); d, me = sys.argv[3], sys.argv[4]
others = [f for f in os.listdir(d) if f.endswith(".jsonl") and f != me + ".jsonl"]
O = {f: L(os.path.join(d, f)) for f in others}
n = {"changed": 0, "toward": 0, "away": 0, "no_majority": 0}; away = []
for i in b:
    kb, ka = key(b[i]), key(a[i])
    if kb == ka: continue
    n["changed"] += 1
    top, cnt = collections.Counter(key(O[f][i]) for f in others).most_common(1)[0]
    if cnt >= 4 and ka == top: n["toward"] += 1
    elif cnt >= 4 and kb == top: n["away"] += 1; away.append(i)
    else: n["no_majority"] += 1
print("changed %(changed)d | toward the others' answer %(toward)d | away %(away)d | no clear majority %(no_majority)d" % n)
if away: print("away ids:", away[:20])
