# Show the shortest cases where one library differs from the reference. Usage: show.py CASES PREFIX LIB KIND [N]
# KIND: wrong (another expansion), refused (valid template refused), accepted (invalid template accepted).
# Only the variables the template names are printed.
import sys, os, json, re
sys.path.insert(0, os.path.dirname(__file__)); from ref import expand_ok as expand_all, TemplateError
cases = [json.loads(l) for l in open(sys.argv[1])]; pre, lib, kind = sys.argv[2:5]; n = int(sys.argv[5]) if len(sys.argv) > 5 else 10
hits = []
for c, r in zip(cases, map(json.loads, open(f"{pre}_{lib}.jl"))):
    want = c.get("want")
    if want is None:
        try: want = sorted(expand_all(c["t"], c["v"]))
        except TemplateError as e: want = False
    k = ("accepted" if r["ok"] else None) if want is False else ("refused" if not r["ok"] else (None if r["s"] in want else "wrong"))
    if k == kind:
        names = {re.sub(r"(:\d*|\*)$", "", vs.lstrip("+#./;?&=,!@|")) for e in re.findall(r"\{([^}]*)\}", c["t"]) for vs in e.split(",")}
        hits.append((c["t"], {k2: v for k2, v in c["v"].items() if k2 in names}, r.get("s", r.get("e")), want if want is False else want[0]))
hits.sort(key=lambda h: len(h[0]) + len(json.dumps(h[1])))
for t, v, got, want in hits[:n]: print(f"  {t!r} {json.dumps(v, ensure_ascii=False)}\n      got  {got!r}\n      want {want!r}")
print("  ", len(hits), "in all")
