# Compare libraries on generated fields. Go httpsfv and Rust sfv (both 100% on the suite) are
# the reference where they agree; where they disagree, the case is listed for checking by hand.
# Usage: python3 -I diffsf.py cases.jsonl dir
import json, os, sys, collections
from decimal import Decimal
def norm(v, loose):  # same value comparison as score.py
    if isinstance(v, bool) or v is None or isinstance(v, str): return v
    if isinstance(v, dict) and "__decimal" in v: v = Decimal(v["__decimal"])
    if isinstance(v, (int, Decimal)):
        dd = Decimal(v).normalize() if v != 0 else Decimal(0)
        if loose: return ("num", str(dd))
        return ("dec" if isinstance(v, Decimal) else "int", str(dd))
    if isinstance(v, list): return tuple(norm(x, loose) for x in v)
    if isinstance(v, dict): return tuple(sorted((k, norm(x, loose)) for k, x in v.items()))
    return v
LOOSE = {"structured-headers", "structured-field-values"}
cases = {json.loads(l)["id"]: json.loads(l) for l in open(sys.argv[1])}
d = sys.argv[2]
R = {f[3:-6]: {o["id"]: o for o in (json.loads(l, parse_float=Decimal) for l in open(os.path.join(d, f)))}
     for f in os.listdir(d) if f.startswith("rg_") and f.endswith(".jsonl")}
def key(o, loose): return "FAIL" if "value" not in o else repr(norm(o["value"], loose))
refdis = []; bylib = collections.defaultdict(list); agree = 0
for i in cases:
    g, r = R["httpsfv"][i], R["sfv"][i]
    if key(g, False) != key(r, False): refdis.append(i); continue
    agree += 1
    for lib, out in R.items():
        if lib in ("httpsfv", "sfv"): continue
        loose = lib in LOOSE
        if key(out[i], loose) != key(r, loose): bylib[lib].append(i)
print("cases %d | Go and Rust agree %d | Go and Rust disagree %d" % (len(cases), agree, len(refdis)))
for lib, ids in sorted(bylib.items()):
    acc = sum(1 for i in ids if "value" in R[lib][i] and "value" not in R["sfv"][i])
    rej = sum(1 for i in ids if "value" not in R[lib][i] and "value" in R["sfv"][i])
    print("  %-24s differs from both %5d  (accepts what they refuse %d, refuses what they accept %d, other %d)" % (lib, len(ids), acc, rej, len(ids) - acc - rej))
json.dump({"refdis": refdis, "bylib": bylib}, open("diff.json", "w"))
