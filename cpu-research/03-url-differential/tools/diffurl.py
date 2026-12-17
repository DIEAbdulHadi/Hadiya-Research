# Compare URL parsers line by line. Usage: diffurl.py <cases.jl> <out.json>
import json, subprocess, sys, collections
P = {"whatwg-url (reference)": ["node", "decoders/js/dec.mjs", "whatwg"], "node (ada 2.9)": ["node", "decoders/js/dec.mjs", "node"],
     "ada 4.1 (py)": ["env", "PYTHONPATH=work/pylib", "python3", "decoders/py/dec.py"], "rust url 2.5": ["decoders/rust/target/release/urldec"]}
cases = [json.loads(l) for l in open(sys.argv[1])]
data = open(sys.argv[1]).read()
res = {}
for n, c in P.items():
    r = subprocess.run(c, input=data, capture_output=True, text=True)
    res[n] = [json.loads(l) for l in r.stdout.split("\n") if l]
    assert len(res[n]) == len(cases), (n, len(res[n]), r.stderr[-500:])
out = []; stats = collections.Counter()
for k, case in enumerate(cases):
    groups = {}
    for n in P: groups.setdefault(json.dumps(res[n][k], sort_keys=True), []).append(n)
    if len(groups) > 1:
        ref = json.dumps(res["whatwg-url (reference)"][k], sort_keys=True)
        odd = sorted(n for g, ns in groups.items() if g != ref for n in ns)
        stats[tuple(odd)] += 1
        out.append({"case": case, "results": {n: res[n][k] for n in P}, "differs_from_reference": odd})
json.dump(out, open(sys.argv[2], "w"), indent=0)
print(len(cases), "cases;", len(out), "disagreements")
for k, v in stats.most_common(): print(v, "differ from the reference:", ", ".join(k))
