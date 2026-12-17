# Score content-negotiation libraries against tools/ref.py (RFC 9110 12.5.1) on cases.jl. Reports, for three input
# classes: all headers; valid-q headers (every q a valid RFC 9110 qvalue); and unambiguous headers (valid-q and no
# offer matched by two equally specific ranges with different q). A library is "right" when its acceptable offers,
# and their quality values where it exposes them, equal the reference's. Usage: score.py CASES PREFIX LIB...
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__)); import ref
QLIBS = {"webob", "werkzeug"}  # expose a per-offer quality; others expose an ordered acceptable list (set compared)
cases = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
refacc = [ref.acceptable(c["h"], c["offers"]) for c in cases]
def ambiguous(c):
    rs = ref.parse_accept(c["h"])
    for off in c["offers"]:
        ot, os_ = off.lower().split("/", 1); best = {}
        for (t, s, p, q) in rs:
            sc = ref._specificity(t, s, p, ot, os_, {})
            if sc is None: continue
            best.setdefault(sc, set()).add(round(q, 3))
        if any(len(v) > 1 for v in best.values()): return True
    return False
cls = []
for c in cases:
    if not ref.valid_header(c["h"]): cls.append("invalid-q")
    elif ambiguous(c): cls.append("ambiguous")
    else: cls.append("clean")
def differs(lib, r, rr):
    if not r.get("ok"): return True
    if lib in QLIBS:
        got = r["q"]
        if set(got) != set(rr): return True
        return any(abs(float(got[o]) - float(rr[o])) > 1e-9 for o in rr)
    o = r.get("order")
    return (not isinstance(o, list)) or set(o) != set(rr)
print(f"{'library':14} {'all':>12} {'valid-q':>12} {'unambiguous':>14}")
for lib in sys.argv[3:]:
    rs = [json.loads(l) for l in open(f"{sys.argv[2]}_{lib}.jl", encoding="utf-8")]
    tot = {"all": [0, 0], "valid-q": [0, 0], "unambiguous": [0, 0]}
    for c, r, rr, k in zip(cases, rs, refacc, cls):
        d = differs(lib, r, rr)
        for bucket in (["all"] + (["valid-q"] if k != "invalid-q" else []) + (["unambiguous"] if k == "clean" else [])):
            tot[bucket][0] += 1; tot[bucket][1] += (0 if d else 1)
    def cell(b): a, g = tot[b][1], tot[b][0]; return f"{a}/{g}"
    print(f"{lib:14} {cell('all'):>12} {cell('valid-q'):>12} {cell('unambiguous'):>14}")
