# Shared normaliser for the KDL decoders' JSON output.
# Numbers are compared as IEEE 754 doubles (mode "float") or as exact decimals (mode "exact").
# KDL leaves number representation to each implementation, so "float" is the fair default.
from decimal import Decimal, InvalidOperation
import json

def numkey(s, mode):
    if s in ("inf", "-inf", "nan"): return s
    try: d = Decimal(s)
    except InvalidOperation: return "BAD:" + s
    if mode == "exact":
        if d == 0: return "0"
        return format(d.normalize(), "f") if abs(d.adjusted()) < 40 else str(d.normalize())
    f = float(d)
    if f != f: return "nan"
    return repr(f + 0.0) if f != 0 else "0.0"

def val(v, mode):
    if v["k"] == "n": return (v["t"], "n", numkey(v["v"], mode))
    return (v["t"], v["k"], v["v"])

def node(n, mode):
    props = {}
    for k, v in n["p"]: props[k] = val(v, mode)
    return (n["t"], n["n"], tuple(val(a, mode) for a in n["a"]),
            tuple(sorted(props.items())), tuple(node(c, mode) for c in n["c"]))

def doc(rec, mode="float"):
    if not rec["ok"]: return None
    return tuple(node(n, mode) for n in rec["v"])

def load(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line); out[r["f"]] = r
    return out
