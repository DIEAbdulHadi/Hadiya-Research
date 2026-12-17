# Show the smallest files where LIB is wrong or rejects a valid file. Usage: show.py PREFIX LIB [N] [cat]
import sys, json
pre, lib = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 5; cat = sys.argv[4] if len(sys.argv) > 4 else "valid"
res = {r["f"]: r for r in map(json.loads, open(f"{pre}_{lib}.jl", encoding="utf-8"))}
bad = []
for f, r in res.items():
    e = json.load(open(f[:-4] + ".exp.json", encoding="utf-8"))
    if e["cat"] != cat: continue
    if not r["ok"] or r["v"] != e["rows"]: bad.append((len(open(f, encoding="utf-8", newline="").read()), f, r, e))
bad.sort(key=lambda x: x[0])
for _, f, r, e in bad[:n]:
    print(repr(open(f, encoding="utf-8", newline="").read())[:120]); print("   expected", json.dumps(e["rows"], ensure_ascii=False)[:110]); print("   got     ", (json.dumps(r["v"], ensure_ascii=False) if r["ok"] else "REJECT " + r["e"])[:110])
