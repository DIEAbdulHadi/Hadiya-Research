# Canonical form of a JSON value for comparing libraries: numbers as floats (1 and 1.0 are the same JSON number
# in most libraries' eyes, and RFC 6902 compares numbers by value), object keys sorted.
import json
def canon(v):
    if isinstance(v, bool) or v is None: return v
    if isinstance(v, (int, float)): return ("n", float(v))
    if isinstance(v, str): return v
    if isinstance(v, list): return ["A"] + [canon(x) for x in v]
    if isinstance(v, dict): return ["O"] + sorted([k, canon(x)] for k, x in v.items())
    return repr(v)
def key(rec):
    return "REJECT" if not rec["ok"] else json.dumps(canon(rec["v"]))
def load(path):
    out = {}
    for l in open(path, encoding="utf-8"):
        if l.strip(): d = json.loads(l); out[d["f"]] = d
    return out
