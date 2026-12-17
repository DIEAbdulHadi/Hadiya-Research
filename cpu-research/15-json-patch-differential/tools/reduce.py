# Reduce a case while a library still crashes: drop patch operations, then drop document members.
# Usage: reduce.py CASE LIB   (LIB = go-jsonpatch | rust-json-patch | python-jsonpatch | a JS name from dec.mjs)
import json, sys, subprocess, tempfile, os, copy
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CMD = {"go-jsonpatch": [f"{W}/go/jpdec"], "rust-json-patch": [f"{W}/rust/target/release/jpdec"], "python-jsonpatch": [f"{W}/venv/bin/python", "-I", f"{W}/py/dec.py"]}
case, lib = json.load(open(sys.argv[1])), sys.argv[2]
cmd = CMD.get(lib, ["node", f"{W}/js/dec.mjs", lib])
def crashes(c):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t: json.dump(c, t)
    r = subprocess.run(cmd, input=t.name + "\n", capture_output=True, text=True, cwd=f"{W}/js"); os.unlink(t.name)
    try: return json.loads(r.stdout.strip().split("\n")[-1]).get("panic", False)
    except Exception: return False
assert crashes(case)
changed = True
while changed:
    changed = False
    for i in range(len(case["patch"])):
        c = copy.deepcopy(case); del c["patch"][i]
        if c["patch"] and crashes(c): case = c; changed = True; break
    if changed: continue
    if isinstance(case["doc"], dict):
        for k in list(case["doc"]):
            c = copy.deepcopy(case); del c["doc"][k]
            if crashes(c): case = c; changed = True; break
    elif isinstance(case["doc"], list) and case["doc"]:
        for i in range(len(case["doc"])):
            c = copy.deepcopy(case); del c["doc"][i]
            if crashes(c): case = c; changed = True; break
    if changed: continue
    for o in case["patch"]:
        if "value" in o and o["value"] not in (0, None):
            c = copy.deepcopy(case); c["patch"][case["patch"].index(o)]["value"] = 0
            if crashes(c): case = c; changed = True; break
print(json.dumps(case))
