# Batch TOML decoder for differential testing (Python standard library tomllib).
import sys, json, math, datetime, tomllib
def t(a, b): return {"type": a, "value": b}
def tag(v):
    if isinstance(v, dict): return {k: tag(x) for k, x in v.items()}
    if isinstance(v, list): return [tag(x) for x in v]
    if isinstance(v, bool): return t("bool", str(v).lower())
    if isinstance(v, int): return t("integer", str(v))
    if isinstance(v, float):
        if math.isnan(v): return t("float", "nan")
        if math.isinf(v): return t("float", "inf" if v > 0 else "-inf")
        return t("float", repr(v))
    if isinstance(v, str): return t("string", v)
    if isinstance(v, datetime.datetime):
        return t("datetime" if v.tzinfo else "datetime-local", v.isoformat())
    if isinstance(v, datetime.date): return t("date-local", v.isoformat())
    if isinstance(v, datetime.time): return t("time-local", v.isoformat())
    return t("UNKNOWN", repr(v))
for path in sys.stdin.read().split("\n"):
    if not path: continue
    rec = {"f": path}
    try:
        with open(path, "rb") as fh: rec["v"] = tag(tomllib.load(fh)); rec["ok"] = True
    except tomllib.TOMLDecodeError as e: rec["ok"] = False; rec["e"] = str(e)
    except Exception as e: rec["ok"] = False; rec["e"] = "CRASH " + type(e).__name__ + ": " + str(e); rec["panic"] = True
    print(json.dumps(rec))
