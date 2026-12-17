# Compare each decoder's parsed cookie-date (g1_<lib>.jl: {"i","ts"}) with the RFC 6265 5.1.1 reference on cases.jl.
# Reports: reference accepts; library accepts; both accept; and among both-accept, how many parse to a DIFFERENT
# instant (a real divergence). Usage: score.py CASES LIB...
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__)); import ref
cs = [json.loads(l)["s"] for l in open(sys.argv[1], encoding="utf-8")]
refts = [ref.parse(s) for s in cs]
print(f"reference (RFC 6265 5.1.1) accepts {sum(t is not None for t in refts)} of {len(cs)}")
for lib in sys.argv[2:]:
    xs = [json.loads(l)["ts"] for l in open(f"g1_{lib}.jl", encoding="utf-8")]
    acc = sum(x is not None for x in xs)
    both = sum(1 for t, x in zip(refts, xs) if t is not None and x is not None)
    diff = sum(1 for t, x in zip(refts, xs) if t is not None and x is not None and t != x)
    print(f"{lib:16} accepts {acc:6}  both-accept {both:6}  different-instant {diff:6}")
