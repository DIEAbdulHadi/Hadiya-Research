# Batch TOML decoder: one JSON line per input path, values in toml-test's tagged form.
# Usage: python dec.py tomli|tomlkit|rtoml|pytomlpp < list-of-paths
import sys, json, math, datetime
which = sys.argv[1]
import os
src = os.environ.get(which.upper() + "_SRC")  # e.g. TOMLKIT_SRC=path/to/checkout to test a patched copy
if src: sys.path.insert(0, src)
if which == "tomli":
    import tomli as lib; loads = lambda s: lib.loads(s)
elif which == "tomlkit":
    import tomlkit as lib; loads = lambda s: lib.parse(s).unwrap()
elif which == "rtoml":
    import rtoml as lib; loads = lambda s: lib.loads(s, none_value=None)
elif which == "pytomlpp":
    import pytomlpp as lib; loads = lambda s: lib.loads(s)
def t(a, b): return {"type": a, "value": b}
def tag(v):
    if isinstance(v, dict): return {str(k): tag(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)): return [tag(x) for x in v]
    if isinstance(v, bool): return t("bool", str(v).lower())
    if isinstance(v, int): return t("integer", str(int(v)))
    if isinstance(v, float):
        if math.isnan(v): return t("float", "nan")
        if math.isinf(v): return t("float", "inf" if v > 0 else "-inf")
        return t("float", repr(float(v)))
    if isinstance(v, str): return t("string", str(v))
    if isinstance(v, datetime.datetime):
        return t("datetime" if v.tzinfo else "datetime-local", v.isoformat())
    if isinstance(v, datetime.date): return t("date-local", v.isoformat())
    if isinstance(v, datetime.time): return t("time-local", v.isoformat())
    return t("UNKNOWN", repr(v))
# a parse error is any exception except these, which point to a bug in the parser itself
CRASHES = (RecursionError, MemoryError, TypeError, AttributeError, KeyError, IndexError, AssertionError, NameError, SystemError, OverflowError)
for path in sys.stdin.read().split("\n"):
    if not path: continue
    rec = {"f": path}
    try:
        raw = open(path, "rb").read()
        try: text = raw.decode("utf-8")
        except UnicodeDecodeError as e: raise ValueError("invalid UTF-8") from e
        rec["v"] = tag(loads(text)); rec["ok"] = True
    except CRASHES as e: rec["ok"] = False; rec["e"] = ("CRASH " + type(e).__name__ + ": " + str(e))[:300]; rec["panic"] = True
    except Exception as e: rec["ok"] = False; rec["e"] = (type(e).__name__ + ": " + str(e))[:300]
    print(json.dumps(rec), flush=True)
