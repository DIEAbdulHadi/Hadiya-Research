# Run small hand-written KDL cases through all seven decoders and print each result.
# Usage: cases.py FILE   (one case per line, Python string-literal escapes allowed)
import sys, os, json, subprocess, ast
sys.path.insert(0, os.path.dirname(__file__))
cases = [ast.literal_eval(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip() and not l.startswith("#")]
os.makedirs("cases_tmp", exist_ok=True)
paths = []
for i, c in enumerate(cases):
    p = os.path.abspath(f"cases_tmp/c{i:03d}.kdl"); open(p, "w", encoding="utf-8", newline="").write(c); paths.append(p)
open("cases_tmp/list.txt", "w").write("\n".join(paths) + "\n")
env = dict(os.environ)
subprocess.run(["sh", "tools/rundec.sh", "cases_tmp/list.txt", "cases_tmp/r"], env=env, check=True)
LIBS = ["kdl-rs", "kdl-py", "ckdl", "kdljs", "bgotink", "gokdl2", "kdl-rb"]
res = {k: {json.loads(l)["f"]: json.loads(l) for l in open(f"cases_tmp/r_{k}.jl", encoding="utf-8")} for k in LIBS}
def short(r):
    if not r["ok"]: return "ERR"
    def n(x): return [x["n"]] + [a["v"] for a in x["a"]] + [f"{k}={v['v']}" for k, v in x["p"]] + ([[n(c) for c in x["c"]]] if x["c"] else [])
    return json.dumps([n(x) for x in r["v"]], ensure_ascii=False)
for c, p in zip(cases, paths):
    print(repr(c))
    groups = {}
    for k in LIBS: groups.setdefault(short(res[k][p]), []).append(k)
    for v, ks in groups.items(): print(f"    {','.join(ks):45s} {v[:90]}")
