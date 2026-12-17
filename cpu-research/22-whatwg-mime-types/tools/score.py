# Compare decoder output (r_LIB.jl) with the reference for every case. Usage: score.py CASES PREFIX LIB... [--extract]
import sys, json
sys.path.insert(0, __import__("os").path.dirname(__file__))
import ref
args = [a for a in sys.argv[1:] if not a.startswith("--")]
ext = "--extract" in sys.argv
cases = [json.loads(l)["s"] for l in open(args[0], encoding="utf-8")]
want = [ref.extract(s) if ext else ref.parse_serialize(s) for s in cases]
for lib in args[2:]:
    rs = [json.loads(l) for l in open(f"{args[1]}_{lib}.jl", encoding="utf-8")]
    good = sum(1 for r, w in zip(rs, want) if r.get("ok") and r["s"] == w)
    print(f"{lib:22} {good}/{len(cases)} match, {sum(1 for r in rs if not r.get('ok'))} threw")
