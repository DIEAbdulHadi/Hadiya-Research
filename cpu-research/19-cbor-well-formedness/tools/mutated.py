# For mutated inputs: count, per decoder, items accepted although not well-formed (RFC 8949 appendix C, checked by
# tools/wellformed.py), and well-formed items refused (often for validity: UTF-8, tag content). Usage: mutated.py CASES PREFIX LIB...
import sys, json, os, collections
sys.path.insert(0, os.path.dirname(__file__)); from wellformed import wf
cases = [json.loads(l)["hex"] for l in open(sys.argv[1])]; W = [wf(bytes.fromhex(h)) for h in cases]
print(f"{len(cases)} mutated items, {sum(W)} still well-formed")
for k in sys.argv[3:]:
    rs = [json.loads(l) for l in open(f"{sys.argv[2]}_{k}.jl")]
    a = sum(r["ok"] and not w for r, w in zip(rs, W)); b = sum((not r["ok"]) and w for r, w in zip(rs, W)); c = sum("CRASH" in r.get("e", "") for r in rs)
    print(f"  {k:15s} accepted though not well-formed {a:5d}   refused though well-formed {b:5d}   crashes {c}")
