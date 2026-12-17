# Score media type parsers against tools/ref.py. For each valid case without repeated parameter names: right (same
# type, subtype and parameters; names and type compared without case, values exactly), wrong, or refused. For each
# invalid case: accepted or refused. Cases with a repeated name or a "*" in a name (RFC 2231) are not scored. Usage: score.py CASES PREFIX LIB...  [--show LIB N]
import sys, json, os, collections
sys.path.insert(0, os.path.dirname(__file__)); import ref
def norm(r):
    return (r["t"].lower(), (r["st"] or "").lower(), {k.lower(): v for k, v in r["p"]})
def classify(s, r):
    m = ref.parse(s)
    if m is None: return "invalid-accepted" if r.get("ok") else "invalid-refused"
    if ref.has_dup(m): return "dup"
    if ref.has_ext(m): return "ext"
    if not r.get("ok"): return "valid-refused"
    return "valid-right" if norm(r) == (m[0], m[1], dict(m[2])) else "valid-wrong"
args = [a for a in sys.argv[1:] if not a.startswith("--")]
show = None
if "--show" in sys.argv:
    k = sys.argv.index("--show"); show = (sys.argv[k + 1], int(sys.argv[k + 2])); args = [a for a in args if a not in show[0:1] and a != str(show[1])]
cases = [json.loads(l)["s"] for l in open(args[0], encoding="utf-8")]
print(f"{'library':18} {'valid right':>12} {'wrong':>7} {'refused':>8} | {'invalid accepted':>16} {'refused':>8}")
for lib in args[2:]:
    rs = [json.loads(l) for l in open(f"{args[1]}_{lib}.jl", encoding="utf-8")]
    c = collections.Counter(classify(s, r) for s, r in zip(cases, rs))
    print(f"{lib:18} {c['valid-right']:>12} {c['valid-wrong']:>7} {c['valid-refused']:>8} | {c['invalid-accepted']:>16} {c['invalid-refused']:>8}")
if show:
    lib, n = show
    rs = [json.loads(l) for l in open(f"{args[1]}_{lib}.jl", encoding="utf-8")]
    for kind in ["valid-wrong", "valid-refused"]:
        ex = sorted(((s, r) for s, r in zip(cases, rs) if classify(s, r) == kind), key=lambda x: len(x[0]))[:n]
        for s, r in ex: print(kind, repr(s)[:80], "->", (json.dumps([r.get("t"), r.get("st"), r.get("p")], ensure_ascii=False) if r.get("ok") else r["e"])[:110], "| ref", ref.parse(s))
