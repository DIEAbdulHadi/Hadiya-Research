# For one library, name the deviation behind each difference: the first single deviation of tools/ref.py (FLAGS)
# that reproduces the library's result, or "unexplained". Usage: explain.py CASES PREFIX LIB [KIND]
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); import ref
DEV = ["raw-nonascii-literal", "empty-composite-defined", "empty-composite-defined+empty-composite-no-equals", "prefix-utf16", "named-empty-equals", "prefix-on-composite-ignored", "encode-name"]
def run(t, v, flags):
    ref.FLAGS.clear(); ref.FLAGS.update(flags)
    try: return ref.expand_all(t, v) if flags else ref.expand_ok(t, v)
    except ref.TemplateError: return False
    finally: ref.FLAGS.clear()
cases = [json.loads(l) for l in open(sys.argv[1])]; pre, lib = sys.argv[2], sys.argv[3]; kinds = sys.argv[4:] or ["wrong", "accepted"]
cnt = collections.Counter(); ex = {}
for c, r in zip(cases, map(json.loads, open(f"{pre}_{lib}.jl"))):
    want = run(c["t"], c["v"], [])
    if want is False and r["ok"]: k = "accepted"
    elif want is not False and r["ok"] and r["s"] not in want: k = "wrong"
    else: continue
    if k not in kinds: continue
    why = "unexplained"
    for d in DEV:
        alt = run(c["t"], c["v"], d.split("+"))
        if alt is not False and r["s"] in alt: why = d; break
    cnt[(k, why)] += 1; ex.setdefault((k, why), (c["t"], r["s"]))
for (k, why), n in cnt.most_common(): print(f"  {lib:18s} {k:9s} {n:6d} {why:50s} e.g. {ex[(k, why)][0]!r} -> {ex[(k, why)][1]!r}"[:240])
