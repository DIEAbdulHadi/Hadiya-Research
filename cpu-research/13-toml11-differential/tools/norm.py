# Comparing tagged TOML values from different parsers.
# Two parsers "agree" on a document when every leaf matches after these allowances, which TOML or the language allows:
#  - js-toml returns one JS number type for integers and floats, so its numbers are compared by value only;
#  - js-toml, smol-toml, toml-eslint-parser (its Date values) and tomlc17 keep date-time fractions to milliseconds (TOML: extra precision may be truncated),
#    and the Python parsers to microseconds, so fractions are cut to the coarser of the two sides;
#  - a multi-line string may store its newlines as LF or CRLF (TOML lets parsers normalise them);
#  - an offset date-time is compared as an instant; 'T' or space, 'Z' or '+00:00', and a time written without seconds
#    are the same value.
import json, re, math, datetime
LOOSE_NUM = {"js-toml"}
MS = {"js-toml", "smol-toml", "tomlc17", "toml-eslint-parser"}
US = {"tomli", "tomlkit", "rtoml"}  # Python datetime keeps microseconds
DT = re.compile(r"^([+-]?\d{4,6})-(\d{2})-(\d{2})(?:[Tt ](\d{2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?)?([Zz]|[+-]\d{2}:\d{2})?$")
TM = re.compile(r"^(\d{2}):(\d{2})(?::(\d{2})(?:\.(\d+))?)?$")
def load(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if line:
            d = json.loads(line); out[d["f"]] = d
    return out
def _days(y, m, d):
    # days since 1970-01-01 in the proleptic Gregorian calendar, for any year (also 0 and negative years)
    y -= m <= 2; era = (y if y >= 0 else y - 399) // 400; yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1; doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468
def _frac(s, ms):
    ns = int((s or "").ljust(9, "0")[:9])
    if ms == "us": return ns // 1000 * 1000
    return ns // 1_000_000 * 1_000_000 if ms else ns
def leaf(x, loose, ms):
    ty, v = x["type"], x["value"]
    if ty in ("integer", "float", "number"):
        if v in ("nan", "+nan", "-nan"): return ("n", "nan") if loose or ty == "number" else (ty[0], "nan")
        if v in ("inf", "+inf"): f = math.inf
        elif v == "-inf": f = -math.inf
        else:
            try: f = int(v) if ty == "integer" else float(v)
            except ValueError: return ("bad", ty, v)
        if loose or ty == "number": return ("n", float(f) if abs(f) < 2**53 or isinstance(f, float) else f, )
        return ("i", f) if ty == "integer" else ("f", repr(float(f)))
    if ty in ("datetime", "datetime-local", "date-local"):
        m = DT.match(v.strip())
        if not m: return ("bad", ty, v)
        y, mo, d, hh, mi, ss, fr, off = m.groups()
        if ty == "date-local": return (ty, y, mo, d)
        base = (int(y), int(mo), int(d), int(hh or 0), int(mi or 0), int(ss or 0), _frac(fr, ms))
        if ty == "datetime-local": return (ty,) + base
        if not off: return ("bad", ty, v)
        sign = 0 if off in "Zz" else (1 if off[0] == "+" else -1)
        mins = 0 if not sign else sign * (int(off[1:3]) * 60 + int(off[4:6]))
        secs = _days(int(y), int(mo), int(d)) * 86400 + int(hh or 0) * 3600 + int(mi or 0) * 60 + int(ss or 0) - mins * 60
        return (ty, secs, base[6])
    if ty == "time-local":
        m = TM.match(v.strip())
        if not m: return ("bad", ty, v)
        hh, mi, ss, fr = m.groups()
        return (ty, int(hh), int(mi), int(ss or 0), _frac(fr, ms))
    if ty == "string":  # newline style in multi-line strings is free
        while "\r\n" in v: v = v.replace("\r\n", "\n")
        return ("s", v)
    if ty == "bool": return ("b", v)
    return ("bad", ty, v)
def canon(v, loose=False, ms=False):
    if isinstance(v, dict):
        if set(v) == {"type", "value"} and isinstance(v["type"], str) and not isinstance(v["value"], (dict, list)):
            return leaf(v, loose, ms)
        return ("T", tuple(sorted((k, canon(x, loose, ms)) for k, x in v.items())))
    if isinstance(v, list): return ("A", tuple(canon(x, loose, ms) for x in v))
    return ("bad", repr(v))
def key(rec, lib, other=None):
    """Canonical key of a decoder result, made comparable with 'other' (a library name or None)."""
    if not rec["ok"]: return "REJECT"
    loose = lib in LOOSE_NUM or other in LOOSE_NUM
    ms = True if (lib in MS or other in MS) else ("us" if (lib in US or other in US) else False)
    return json.dumps(canon(rec["v"], loose, ms), default=str)
def agree(ra, la, rb, lb):
    return key(ra, la, lb) == key(rb, lb, la)
