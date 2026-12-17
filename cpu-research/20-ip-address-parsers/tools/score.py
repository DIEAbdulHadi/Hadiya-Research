# Score each parser against tools/ref.py (RFC 3986 grammar, RFC 5952 text). Strings with a "%" (a zone ID, which
# RFC 4007 allows in some contexts) are counted apart. Usage: score.py CASES PREFIX LIB...
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(__file__)); from ref import parse, canon
cases = [json.loads(l)["s"] for l in open(sys.argv[1])]; pre = sys.argv[2]
R = [parse(s) for s in cases]
nv = sum(r is not None for r in R); nz = sum("%" in s for s in cases)
print(f"{len(cases)} strings: {nv} valid by the grammar, {len(cases) - nv - nz} invalid, {nz} with a zone (%)")
print(f"  {'parser':18s} {'valid ok':>9s} {'wrong value':>11s} {'refused':>8s} {'invalid accepted':>16s} {'zone accepted':>13s} {'not RFC 5952 text':>17s}")
for k in sys.argv[3:]:
    c = collections.Counter()
    for s, r, x in zip(cases, R, map(json.loads, open(f"{pre}_{k}.jl"))):
        if "%" in s: c["zone"] += x["ok"]; continue
        if r is None: c["bad"] += x["ok"]; continue
        if not x["ok"]: c["refused"] += 1; continue
        if "b" in x and bytes.fromhex(x["b"]) != r and not (len(r) == 4 and bytes.fromhex(x["b"]) == b"\0" * 10 + b"\xff\xff" + r): c["wrong"] += 1; continue
        c["ok"] += 1
        if len(r) == 16 and "s" in x and x["s"] != canon(r): c["text"] += 1
    print(f"  {k:18s} {c['ok']:9d} {c['wrong']:11d} {c['refused']:8d} {c['bad']:16d} {c['zone']:13d} {c['text']:17d}")
