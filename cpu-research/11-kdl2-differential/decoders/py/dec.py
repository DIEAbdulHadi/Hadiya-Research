# Batch KDL 2.0 decoder for differential testing.
# Usage: python dec.py kdlpy|ckdl < list-of-paths  ->  one JSON line per file.
# Output model: node = {"t": tag, "n": name, "a": [value], "p": [[key, value]], "c": [node]}
# value = {"t": tag, "k": "s"|"n"|"b"|"z", "v": ...}; numbers are sent as text.
import sys, json, math
which = sys.argv[1]

def num(x):
    if isinstance(x, float):
        if math.isnan(x): return "nan"
        if math.isinf(x): return "inf" if x > 0 else "-inf"
        return repr(x)
    return str(x)

if which == "kdlpy":
    import kdl
    cfg = kdl.ParseConfig(nativeUntaggedValues=False, nativeTaggedValues=False, version=2)
    def val(x):
        tag = getattr(x, "tag", None)
        n = type(x).__name__
        if n.endswith("String"): return {"t": tag, "k": "s", "v": x.value}
        if n == "Bool": return {"t": tag, "k": "b", "v": x.value}
        if n == "Null": return {"t": tag, "k": "z", "v": None}
        if n == "Decimal":
            m, e = x.mantissa, x.exponent
            if isinstance(m, int): s = f"{m}e{e}"
            else: s = f"{repr(m)}e{e}"
            return {"t": tag, "k": "n", "v": s}
        if n in ("Hex", "Octal", "Binary", "Infinity", "NaN"):
            return {"t": tag, "k": "n", "v": num(x.value)}
        return {"t": tag, "k": "?", "v": repr(x)}
    def node(nd):
        return {"t": nd.tag, "n": nd.name, "a": [val(a) for a in nd.args],
                "p": [[k, val(v)] for k, v in nd.props.items()], "c": [node(c) for c in nd.nodes]}
    def parse(text): return [node(n) for n in kdl.parse(text, config=cfg).nodes]
    Err = kdl.ParseError
else:
    import ckdl
    def val(x):
        tag = None
        if type(x).__name__ == "Value": tag, x = x.type_annotation, x.value
        if isinstance(x, bool): return {"t": tag, "k": "b", "v": x}
        if x is None: return {"t": tag, "k": "z", "v": None}
        if isinstance(x, str): return {"t": tag, "k": "s", "v": x}
        if isinstance(x, (int, float)): return {"t": tag, "k": "n", "v": num(x)}
        return {"t": tag, "k": "?", "v": repr(x)}
    def node(nd):
        return {"t": nd.type_annotation, "n": nd.name, "a": [val(a) for a in nd.args],
                "p": [[k, val(v)] for k, v in nd.properties.items()], "c": [node(c) for c in nd.children]}
    def parse(text): return [node(n) for n in ckdl.parse(text, version=2).nodes]
    Err = ckdl.ParseError

for path in sys.stdin.read().split("\n"):
    if not path: continue
    rec = {"f": path}
    try:
        with open(path, "rb") as fh: raw = fh.read()
        text = raw.decode("utf-8")
        rec["v"] = parse(text); rec["ok"] = True
    except UnicodeDecodeError as e: rec["ok"] = False; rec["e"] = "not UTF-8"
    except Err as e: rec["ok"] = False; rec["e"] = str(e)[:300]
    except RecursionError as e: rec["ok"] = False; rec["e"] = "CRASH RecursionError"; rec["panic"] = True
    except Exception as e: rec["ok"] = False; rec["e"] = "CRASH " + type(e).__name__ + ": " + str(e)[:200]; rec["panic"] = True
    print(json.dumps(rec, ensure_ascii=False))
