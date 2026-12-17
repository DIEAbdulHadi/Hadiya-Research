# Shared normaliser for the JSON5 decoders' output: objects keep the last value of a repeated key and are
# compared without key order; numbers are compared as IEEE 754 doubles, as JSON5 (an ECMAScript subset) defines them.
import json
def numkey(s):
    if s in ("inf", "-inf", "nan"): return s
    try: f = float(s)
    except ValueError:
        try: f = float(int(s))
        except Exception: return "BAD:" + s
    if f != f: return "nan"
    return repr(f)
def val(v):
    (k, x), = v.items()
    if k == "o":
        d = {}
        for kk, vv in x: d[kk] = val(vv)
        return ("o", tuple(sorted(d.items())))
    if k == "a": return ("a", tuple(val(e) for e in x))
    if k == "n": return ("n", numkey(x))
    return (k, x)
def doc(rec): return val(rec["v"]) if rec["ok"] else None
def load(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line); out[r["f"]] = r
    return out
