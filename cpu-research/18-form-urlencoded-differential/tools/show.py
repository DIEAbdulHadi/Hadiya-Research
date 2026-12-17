# Show the shortest cases where LIB is wrong or refuses. Usage: show.py CASES PREFIX LIB CAT [N]
import sys, json, collections
cases = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]; lib, cat = sys.argv[3], sys.argv[4]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 5
def mm(p):
    m = {}
    for a, b in p: m.setdefault(a, []).append(b)
    return m
sel = []
for c, r in zip(cases, map(json.loads, open(f"{sys.argv[2]}_{lib}.jl", encoding="utf-8"))):
    if c["cat"] != cat: continue
    if not r["ok"]: sel.append((len(c["q"]), c, "REFUSED " + r["e"][:80]))
    elif ("pairs" in r and r["pairs"] != c["pairs"]) or ("map" in r and r["map"] != mm(c["pairs"])): sel.append((len(c["q"]), c, json.dumps(r.get("pairs", r.get("map")), ensure_ascii=False)[:90]))
sel.sort(key=lambda x: x[0])
for _, c, g in sel[:n]: print(f"  {c['q']!r:30} ref {json.dumps(c['pairs'], ensure_ascii=False)[:60]:62} got {g}")
