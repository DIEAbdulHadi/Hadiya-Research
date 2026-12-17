# Score every parser on the official yaml-test-suite: valid cases must parse
# to the data in in.json, error cases must be refused.
# Usage: suite.py <yaml-test-suite data dir> <out.json>
import sys, os, json, subprocess
sys.argv_saved = list(sys.argv)
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import importlib.util
spec = importlib.util.spec_from_file_location("dy", os.path.join(here, "diffyaml.py"))
src = open(os.path.join(here, "diffyaml.py")).read().replace("\nmain()\n", "\n")
dy = {"__file__": os.path.join(here, "diffyaml.py")}; exec(compile(src, "diffyaml", "exec"), dy)
root, outp = sys.argv[1], sys.argv[2]
cases = []
for d, subs, files in os.walk(root):
    if "in.yaml" in files: cases.append(d)
cases.sort()
def jnorm(v):
    if isinstance(v, dict): return {"map": [[k, jnorm(x)] for k, x in v.items()]}
    if isinstance(v, list): return [jnorm(x) for x in v]
    if isinstance(v, bool): return "!bool:" + str(v).lower()
    if v is None: return "!NoneType:None"
    if isinstance(v, (int, float)): return "!number:" + str(v)
    return v
def jstream(text):
    dec = json.JSONDecoder(); i = 0; docs = []
    text = text.strip()
    while i < len(text):
        v, j = dec.raw_decode(text, i); docs.append(jnorm(v)); i = j
        while i < len(text) and text[i].isspace(): i += 1
    return docs
files = [os.path.join(c, "in.yaml") for c in cases]
res = {n: dy["run"](c, files) for n, c in dy["DEC"].items()}
score = {n: {"valid_ok": 0, "valid_total": 0, "error_ok": 0, "error_total": 0, "fails": []} for n in dy["DEC"]}
for c in cases:
    f = os.path.join(c, "in.yaml"); is_err = os.path.exists(os.path.join(c, "error"))
    want = None
    if not is_err and os.path.exists(os.path.join(c, "in.json")):
        try: want = jstream(open(os.path.join(c, "in.json"), encoding="utf-8").read())
        except Exception: want = None
    for n in dy["DEC"]:
        r = res[n].get(f, {"ok": False}); s = score[n]
        if is_err:
            s["error_total"] += 1
            if not r.get("ok"): s["error_ok"] += 1
            else: s["fails"].append(os.path.relpath(c, root) + " (accepted an error case)")
        elif want is not None:
            s["valid_total"] += 1
            if r.get("ok") and dy["canon"](r["v"]) == dy["canon"](want): s["valid_ok"] += 1
            else: s["fails"].append(os.path.relpath(c, root) + (" (refused)" if not r.get("ok") else " (wrong data)"))
json.dump(score, open(outp, "w"), indent=0)
for n, s in score.items():
    print(f"{n:18} valid with expected data: {s['valid_ok']}/{s['valid_total']}   error cases refused: {s['error_ok']}/{s['error_total']}")
