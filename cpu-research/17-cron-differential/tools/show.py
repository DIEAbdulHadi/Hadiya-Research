# Show the shortest cases where LIB differs in a category. Usage: show.py CASES PREFIX LIB CAT KIND [N]   KIND: wrong|refused|accepted|gave
import sys, json, collections
cases = [json.loads(l) for l in open(sys.argv[1])]; res = [json.loads(l) for l in open(f"{sys.argv[2]}_{sys.argv[3]}.jl")]
cat, kind = sys.argv[4], sys.argv[5]; n = int(sys.argv[6]) if len(sys.argv) > 6 else 5; sel = []
for c, r in zip(cases, res):
    if c["cat"] != cat: continue
    if (kind == "wrong" and r["ok"] and r["v"] != c["next"]) or (kind == "refused" and not r["ok"]) or (kind in ("accepted", "gave") and r["ok"]): sel.append((len(c["e"]), c, r))
sel.sort(key=lambda x: x[0]); errs = collections.Counter(r.get("e", "")[:60] for _, _, r in sel)
for _, c, r in sel[:n]: print(f"  {c['e']!r:42} start {c['start']}  ref {c.get('next', ['-'])[0]}  got {r['v'][0] if r['ok'] else 'REFUSED ' + r['e'][:70]}")
if kind == "refused": print("  errors:", errs.most_common(4))
