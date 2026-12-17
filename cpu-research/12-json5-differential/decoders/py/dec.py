# Batch JSON5 decoder for differential testing.
# Usage: python dec.py dpranke|pyjson5|jsonfive < list-of-paths  ->  one JSON line per file.
# Value model: {"o": [[key, v], ...]} {"a": [v, ...]} {"s": str} {"n": number as text} {"b": bool} {"z": null}
import sys, json, math
which = sys.argv[1]
if which == "dpranke":
    import os
    if os.environ.get("DPRANKE_SRC"): sys.path.insert(0, os.environ["DPRANKE_SRC"])
    import json5 as lib; loads = lib.loads; Err = ValueError
elif which == "pyjson5":
    import pyjson5 as lib; loads = lib.loads; Err = (lib.Json5Exception, ValueError)
else:
    import os
    if os.environ.get("JSONFIVE_SRC"): sys.path.insert(0, os.environ["JSONFIVE_SRC"])
    import json5 as lib; loads = lib.loads; Err = (lib.JSON5DecodeError, ValueError)
def num(x):
    if isinstance(x, float):
        if math.isnan(x): return "nan"
        if math.isinf(x): return "inf" if x > 0 else "-inf"
        return repr(x)
    return str(x)
def conv(v, depth=0):
    if isinstance(v, dict): return {"o": [[str(k), conv(x)] for k, x in v.items()]}
    if isinstance(v, (list, tuple)): return {"a": [conv(x) for x in v]}
    if isinstance(v, bool): return {"b": v}
    if v is None: return {"z": None}
    if isinstance(v, str): return {"s": str(v)}
    if isinstance(v, (int, float)): return {"n": num(v)}
    return {"?": repr(v)}
sys.setrecursionlimit(10000)
for path in sys.stdin.read().split("\n"):
    if not path: continue
    rec = {"f": path}
    try:
        with open(path, "rb") as fh: raw = fh.read()
        text = raw.decode("utf-8")
        rec["v"] = conv(loads(text)); rec["ok"] = True
    except UnicodeDecodeError: rec["ok"] = False; rec["e"] = "not UTF-8"
    except RecursionError: rec["ok"] = False; rec["e"] = "CRASH RecursionError"; rec["panic"] = True
    except Err as e: rec["ok"] = False; rec["e"] = str(e)[:300]
    except Exception as e: rec["ok"] = False; rec["e"] = "CRASH " + type(e).__name__ + ": " + str(e)[:200]; rec["panic"] = True
    print(json.dumps(rec))
